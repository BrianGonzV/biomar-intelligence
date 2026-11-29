import json

import pytest

from src.vision.inventario import INVENTARIO, resumir_fichas, validar_fichas


@pytest.fixture
def ficha():
    return {
        "id": "ejemplo-1",
        "url_ficha": "https://example.org/ficha",
        "autor": "Autor de ejemplo",
        "licencia": "licencia de ejemplo",
        "url_licencia": "https://example.org/licencia",
        "fecha_consulta": "2026-11-29",
        "taxon_fuente": "taxón de ejemplo",
        "vista": "lateral",
        "estado": "candidata",
        "motivo": "Pendiente de revisión",
        "revision_taxonomica": "pendiente",
        "revision_derechos": "pendiente",
        "revisor": "",
        "alcance_aprobado": "",
    }


def test_resumen_del_inventario_real():
    fichas = json.loads(INVENTARIO.read_text(encoding="utf-8"))
    resumen = resumir_fichas(fichas)
    assert resumen["total_fichas"] == len(fichas)
    assert sum(resumen["por_estado"].values()) == len(fichas)
    assert any(f["id"] == "IMG-CAND-003" and f["estado"] == "retenida" for f in fichas)


def test_no_aprobar_sin_taxonomia_derechos_y_alcance(ficha):
    ficha["estado"] = "aprobada"
    with pytest.raises(ValueError, match="requiere revisiones"):
        validar_fichas([ficha])
    ficha.update(
        revision_taxonomica="verificada",
        revision_derechos="verificada",
        revisor="REVISOR-1",
        alcance_aprobado="entrenamiento académico",
    )
    assert resumir_fichas([ficha])["por_estado"] == {"aprobada": 1}


def test_rechaza_ids_duplicados_y_fechas_invalidas(ficha):
    with pytest.raises(ValueError, match="duplicado"):
        validar_fichas([ficha, ficha.copy()])
    ficha["fecha_consulta"] = "2026-02-30"
    with pytest.raises(ValueError, match="fecha"):
        validar_fichas([ficha])
