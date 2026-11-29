from pathlib import Path

import yaml

from src.ml.features import ESPECIES_OBJETIVO


def test_catalogo_provisional_es_coherente_con_piloto_tabular():
    ruta = Path(__file__).resolve().parents[1] / "configs/clases.yaml"
    catalogo = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    clases = catalogo["clases"]
    assert catalogo["estado"] == "borrador_pendiente_especialista"
    assert {clase["nombre_tabular"] for clase in clases} == set(ESPECIES_OBJETIVO)
    assert len({clase["id"] for clase in clases}) == len(clases)
    assert all(clase["estado"] == "pendiente_validacion" for clase in clases)
    assert all(clase["nombre_cientifico"] is None for clase in clases)
    assert catalogo["rechazo"]["umbral_confianza"] is None
    assert catalogo["rechazo"]["representacion_en_modelo"] == "pendiente"
