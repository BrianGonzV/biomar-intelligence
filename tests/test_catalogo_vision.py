from pathlib import Path

import yaml

from src.ml.features import ESPECIES_OBJETIVO


def test_catalogo_provisional_incluye_las_cuatro_especies_seleccionadas():
    ruta = Path(__file__).resolve().parents[1] / "configs/clases.yaml"
    catalogo = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    clases = catalogo["clases"]
    assert catalogo["estado"] == "borrador_pendiente_especialista"
    seleccionadas = {
        "POTA",
        "CONCHA DE ABANICO",
        "MERLUZA",
        "JUREL",
    }
    assert {clase["nombre_tabular"] for clase in clases} == seleccionadas
    assert len({clase["id"] for clase in clases}) == len(clases)
    assert all(clase["estado"] == "pendiente_validacion" for clase in clases)
    assert all(clase["nombre_cientifico"] is None for clase in clases)
    assert set(ESPECIES_OBJETIVO) < seleccionadas
    assert catalogo["rechazo"]["umbral_confianza"] is None
    assert catalogo["rechazo"]["representacion_en_modelo"] == "estado_de_rechazo_no_clase"


def test_catalogo_visual_tiene_clases_y_taxones_configurados():
    ruta = Path(__file__).resolve().parents[1] / "configs/vision_clases.yaml"
    catalogo = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    clases = {clase["id"]: clase for clase in catalogo["clases"]}
    assert set(clases) == {"POTA", "CONCHA_DE_ABANICO", "MERLUZA", "JUREL"}
    assert clases["MERLUZA"]["nombre_cientifico"] == "Merluccius gayi"
    assert clases["JUREL"]["nombre_cientifico"] == "Trachurus murphyi"
    assert catalogo["rechazo"]["id"] == "NO_IDENTIFICABLE"
    assert catalogo["rechazo"]["clase_entrenable"] is False
    assert catalogo["estado"] == "pendiente_revision_especialista"
    assert catalogo["rechazo"]["umbral_confianza"] == 0.7225787898335284
    assert catalogo["rechazo"]["estado_umbral"] == "provisional_validacion"


def test_entrenamiento_rechaza_etiquetas_fuera_del_catalogo():
    import pytest

    from src.vision.training import _validar_clases_entrenables

    _validar_clases_entrenables(["POTA", "JUREL"])
    with pytest.raises(ValueError, match="NO_IDENTIFICABLE"):
        _validar_clases_entrenables(["POTA", "NO_IDENTIFICABLE"])
    with pytest.raises(ValueError, match="FUERA_DEL_CATALOGO"):
        _validar_clases_entrenables(["FUERA_DEL_CATALOGO"])
