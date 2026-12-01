import io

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
from src.vision.inference import MAX_BYTES, identificar_especie
from src.vision.prepare import crear_plantilla_metadata
from src.vision.schemas import MetadataImagen


def _png(path, color=(20, 50, 90)):
    Image.new("RGB", (32, 24), color).save(path, format="PNG")


def test_metadata_template_is_empty_and_valid():
    metadata = cargar_metadata(
        __import__("pathlib").Path("data/raw/images/metadata.csv")
    )
    assert metadata.empty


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
