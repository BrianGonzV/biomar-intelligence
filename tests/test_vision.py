import io
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from src.vision.calibration import (
    ajustar_temperature,
    bins_fiabilidad,
    curva_cobertura_riesgo,
    error_calibracion_esperado,
    seleccionar_umbral_por_riesgo,
)
from src.vision.dataset import (
    acuerdo_anotadores,
    auditar_dataset,
    candidatos_duplicados,
    cargar_metadata,
    inspeccionar_imagen,
)
from src.vision.enrich_dates import enriquecer_fechas
from src.vision.import_dwc import crear_metadata_candidata
from src.vision.inference import MAX_BYTES, _decidir_salida, identificar_especie
from src.vision.prepare import crear_plantilla_metadata
from src.vision.schemas import MetadataImagen
from src.vision.training import _calcular_pesos_clase


def _png(path, color=(20, 50, 90)):
    Image.new("RGB", (32, 24), color).save(path, format="PNG")


def test_pesos_clase_balanceados_compensan_clases_minoritaria():
    pesos = _calcular_pesos_clase(
        ["COMUN"] * 4 + ["MINORITARIA"],
        ["COMUN", "MINORITARIA"],
    )

    assert np.allclose(pesos, [0.625, 2.5])


def test_metadata_candidates_reflect_owner_curated_labels_and_modeling_policy():
    metadata = cargar_metadata(Path("data/raw/images/metadata.csv"))
    assert not metadata.empty
    assert set(metadata.species_label) == {
        "CONCHA_DE_ABANICO",
        "JUREL",
        "MERLUZA",
        "POTA",
    }
    assert metadata.consent_status.eq("granted").all()
    assert metadata.annotation_status.value_counts().to_dict() == {
        "owner_curated": 372,
        "pending": 4,
    }
    assert metadata.duplicate_of.notna().sum() == 3
    assert metadata.capture_date.notna().any()
    assert metadata.loc[metadata.capture_date.notna(), "capture_date_source"].str.contains(
        "api.gbif.org/v1/occurrence/"
    ).all()
    assert sum(
        MetadataImagen.model_validate(row).autorizada_para_modelado
        for row in metadata.to_dict("records")
    ) > 0


def test_etiqueta_no_identificable_no_se_autoriza_para_entrenamiento():
    registro = {
        "image_id": "unknown-1",
        "file_path": "unknown.png",
        "species_label": "NO_IDENTIFICABLE",
        "specimen_id": "specimen-1",
        "session_id": "session-1",
        "angle": "unknown",
        "lighting": "unknown",
        "source": "test",
        "license": "consent",
        "consent_status": "granted",
        "capture_date": "2026-01-01",
        "capture_date_source": "test fixture",
        "image_quality": "evaluable",
        "annotation_status": "verified",
    }
    assert not MetadataImagen.model_validate(registro).autorizada_para_modelado


def test_modelado_permite_curacion_del_responsable_solo_con_licencia_admisible():
    registro = {
        "image_id": "curada-1",
        "file_path": "curada.png",
        "species_label": "POTA",
        "specimen_id": "specimen-1",
        "session_id": "session-1",
        "angle": "unknown",
        "lighting": "unknown",
        "source": "test",
        "license": "http://creativecommons.org/licenses/by-nc/4.0/",
        "consent_status": "granted",
        "capture_date": "2026-01-01",
        "capture_date_source": "test fixture",
        "image_quality": "evaluable",
        "annotation_status": "owner_curated",
    }

    assert MetadataImagen.model_validate(registro).autorizada_para_modelado

    for licencia in (
        "Usage Conditions Apply",
        "unknown",
        "http://creativecommons.org/licenses/by-nc-nd/4.0/",
        "http://creativecommons.org/licenses/by-nc-sa/4.0/",
    ):
        registro["license"] = licencia
        assert not MetadataImagen.model_validate(registro).autorizada_para_modelado

    registro["license"] = "http://creativecommons.org/licenses/by-nc/4.0/"
    registro["annotation_status"] = "pending"
    assert not MetadataImagen.model_validate(registro).autorizada_para_modelado

    registro["annotation_status"] = "owner_curated"
    registro["duplicate_of"] = "original-1"
    assert not MetadataImagen.model_validate(registro).autorizada_para_modelado
    registro["duplicate_of"] = float("nan")
    assert MetadataImagen.model_validate(registro).autorizada_para_modelado


def test_fecha_sin_fuente_no_autoriza_modelado():
    registro = {
        "image_id": "sin-fuente",
        "file_path": "imagen.png",
        "species_label": "POTA",
        "specimen_id": "specimen-1",
        "session_id": "session-1",
        "angle": "unknown",
        "lighting": "unknown",
        "source": "test",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "consent_status": "granted",
        "capture_date": "2026-01-01",
        "image_quality": "evaluable",
        "annotation_status": "verified",
    }

    assert not MetadataImagen.model_validate(registro).autorizada_para_modelado


def test_enrich_dates_uses_gbif_event_date_and_preserves_unknowns(
    tmp_path, monkeypatch
):
    metadata_path = tmp_path / "metadata.csv"
    pd.DataFrame(
        [
            {"image_id": "dated", "specimen_id": "dwc-123", "capture_date": ""},
            {"image_id": "unknown", "specimen_id": "dwc-456", "capture_date": ""},
            {
                "image_id": "existing",
                "specimen_id": "dwc-789",
                "capture_date": "2020-01-02",
            },
        ]
    ).to_csv(metadata_path, index=False)
    monkeypatch.setattr(
        "src.vision.enrich_dates._obtener_fecha_evento",
        lambda key: {"123": "2024-06-07", "456": None}[key],
    )

    result = enriquecer_fechas(metadata_path)
    rows = pd.read_csv(metadata_path, dtype=str, keep_default_na=False).set_index(
        "image_id"
    )

    assert result["rows_updated"] == 1
    assert rows.loc["dated", "capture_date"] == "2024-06-07"
    assert rows.loc["dated", "capture_date_source"].endswith("/123#eventDate")
    assert "no necesariamente coincide" in rows.loc["dated", "quality_note"]
    assert rows.loc["unknown", "capture_date"] == ""
    assert rows.loc["existing", "capture_date"] == "2020-01-02"


def test_importa_darwin_core_sin_inferir_datos_faltantes(tmp_path):
    root = tmp_path / "images"
    image = root / "darwin_core_archive" / "pota" / "photo.jpg"
    image.parent.mkdir(parents=True)
    _png(image)
    manifest = tmp_path / "manifest.csv"
    pd.DataFrame(
        [
            {
                "path": "pota/photo.jpg",
                "requested_species": "Dosidicus gigas",
                "gbif_id": "123",
                "source_archive": "archive.zip",
                "identifier": "https://example.test/photo.jpg",
                "final_url": "https://example.test/photo.jpg",
                "license": "",
                "status": "downloaded",
            },
            {
                "path": "pota/missing.jpg",
                "requested_species": "Dosidicus gigas",
                "gbif_id": "124",
                "status": "downloaded",
            },
            {
                "path": "pota/failed.jpg",
                "requested_species": "Dosidicus gigas",
                "gbif_id": "125",
                "status": "failed",
            },
        ]
    ).to_csv(manifest, index=False)
    output = tmp_path / "metadata.csv"
    config = Path(__file__).resolve().parents[1] / "configs/vision_clases.yaml"

    resumen = crear_metadata_candidata(
        manifest, output, root, config
    )
    metadata = cargar_metadata(output)

    assert resumen["metadata_rows"] == 1
    assert resumen["omitted_non_downloaded_rows"] == 1
    assert resumen["missing_files_count"] == 1
    row = MetadataImagen.model_validate(metadata.iloc[0].to_dict())
    assert row.species_label == "POTA"
    assert row.license == "unknown"
    assert row.consent_status == "pending"
    assert row.angle == row.lighting == "unknown"
    assert row.capture_date is None
    assert row.capture_date_source is None
    assert row.annotation_status == "pending"
    assert not row.autorizada_para_modelado


def test_generated_metadata_template_never_authorizes_unverified_images(tmp_path):
    images = tmp_path / "images"
    (images / "jurel").mkdir(parents=True)
    (images / "otra_especie").mkdir()
    _png(images / "jurel" / "j1.png")
    _png(images / "otra_especie" / "x1.png")
    template = crear_plantilla_metadata(images, tmp_path / "metadata_template.csv")
    metadata = cargar_metadata(template)

    assert metadata.species_label.tolist() == ["JUREL", "PENDIENTE_REVISION"]
    assert metadata.capture_date.isna().all()
    assert metadata.capture_date_source.isna().all()
    assert not metadata.apply(
        lambda row: MetadataImagen.model_validate(row.to_dict()).autorizada_para_modelado,
        axis=1,
    ).any()


def test_inspecciona_imagen_y_hashes_sin_modificar(tmp_path):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    _png(a)
    a.replace(b)
    resultado = inspeccionar_imagen(b)
    assert resultado["valida"]
    assert len(resultado["sha256"]) == 64
    assert resultado["formato"] == "PNG"


def test_detecta_duplicados_exactos_para_revision_manual(tmp_path):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    _png(a)
    _png(b)
    metadata = pd.DataFrame(
        [
            {
                "image_id": "A",
                "file_path": "a.png",
                "species_label": "POTA",
                "specimen_id": "SP1",
                "session_id": "S1",
                "angle": "lateral",
                "lighting": "diffuse",
                "source": "propia",
                "license": "consent",
                "consent_status": "granted",
                "capture_date": "2026-01-01",
                "capture_date_source": "test fixture",
                "image_quality": "evaluable",
            },
            {
                "image_id": "B",
                "file_path": "b.png",
                "species_label": "POTA",
                "specimen_id": "SP1",
                "session_id": "S1",
                "angle": "lateral",
                "lighting": "diffuse",
                "source": "propia",
                "license": "consent",
                "consent_status": "granted",
                "capture_date": "2026-01-01",
                "capture_date_source": "test fixture",
                "image_quality": "evaluable",
            },
        ]
    )
    audit = auditar_dataset(metadata, tmp_path)
    pares = candidatos_duplicados(audit)
    assert len(pares) == 1
    assert bool(pares.iloc[0].sha256_igual)
    assert bool(pares.iloc[0].revision_manual_requerida)


def test_acuerdo_de_dos_anotadores():
    anotaciones = pd.DataFrame(
        {
            "image_id": ["1", "1", "2", "2"],
            "annotator_id": ["A", "B", "A", "B"],
            "species_label": ["POTA", "POTA", "MERLUZA", "MERLUZA"],
        }
    )
    resultado = acuerdo_anotadores(anotaciones)
    assert resultado["n_imagenes"] == 2
    assert resultado["cohen_kappa"] == 1.0


def test_temperature_scaling_y_metricas_calibracion():
    logits = np.array([[4.0, 0.0], [0.0, 4.0], [2.0, 1.0], [1.0, 2.0]])
    labels = np.array([0, 1, 1, 0])
    ajuste = ajustar_temperature(logits, labels)
    assert ajuste["temperature"] > 0
    probs = np.exp(logits) / np.exp(logits).sum(axis=1, keepdims=True)
    assert 0 <= error_calibracion_esperado(probs, labels) <= 1
    assert bins_fiabilidad(probs, labels)
    curva = curva_cobertura_riesgo(probs, labels, [0.0, 0.5, 1.0])
    assert curva[0]["cobertura"] == 1.0
    seleccion = seleccionar_umbral_por_riesgo(
        probs, labels, riesgo_maximo=0.5, cobertura_minima=0.5
    )
    assert seleccion["estado"] == "seleccionado_en_validacion"
    imposible = seleccionar_umbral_por_riesgo(
        probs, labels, riesgo_maximo=0.0, cobertura_minima=1.0
    )
    assert imposible["estado"] == "sin_umbral_que_cumpla"


def test_identificacion_rechaza_entrada_vacia_y_mime_erroneo():
    vacia = identificar_especie(b"")
    assert vacia.estado == "noevaluable"
    stream = io.BytesIO()
    Image.new("RGB", (16, 16)).save(stream, format="PNG")
    mime = identificar_especie(stream.getvalue(), mime_type="image/jpeg")
    assert mime.estado == "noevaluable"
    assert "mime_no_coincide" in mime.advertencias[0]


def test_salida_de_vision_se_abstiene_sin_umbral_o_con_confianza_baja():
    assert _decidir_salida("POTA", 0.99, None) == (None, "no_identificable")
    assert _decidir_salida("POTA", 0.49, 0.7) == (None, "no_identificable")
    assert _decidir_salida("POTA", 0.8, 0.7) == ("POTA", "ok")
    assert _decidir_salida("NO_IDENTIFICABLE", 0.99, 0.7) == (
        None,
        "no_identificable",
    )


def test_identificacion_maneja_archivo_grande_corrupto_y_modelo_ausente(tmp_path):
    grande = identificar_especie(b"x" * (MAX_BYTES + 1))
    assert grande.estado == "noevaluable"
    assert "demasiado_grande" in grande.advertencias[0]
    corrupta = identificar_especie(b"no es imagen")
    assert corrupta.estado == "noevaluable"
    stream = io.BytesIO()
    Image.new("RGB", (16, 16)).save(stream, format="PNG")
    ausente = identificar_especie(stream.getvalue(), model_path=tmp_path / "missing.pt")
    assert ausente.estado == "modelo_no_cargado"
