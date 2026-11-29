from pathlib import Path


def test_catalogo_relaciona_pregunta_artefacto_y_limite():
    ruta = (
        Path(__file__).resolve().parents[1]
        / "docs"
        / "ux"
        / "catalogo_visualizaciones.md"
    )
    contenido = ruta.read_text(encoding="utf-8")

    for identificador in (
        "MAP-01",
        "MAP-02",
        "MAP-03",
        "MAP-04",
        "MAP-05",
        "VIS-01",
        "VIS-02",
        "VIS-03",
        "VIS-04",
        "VIS-05",
    ):
        assert identificador in contenido
    for artefacto in (
        "figura_puertos",
        "figura_puertos_mensual",
        "figura_comparacion",
        "mapa_columnas_3d",
        "png_mapa_informe",
        "src/vision/metricas.py",
    ):
        assert artefacto in contenido


def test_catalogo_no_afirma_integracion_ni_resultados_vision_inexistentes():
    ruta = (
        Path(__file__).resolve().parents[1]
        / "docs"
        / "ux"
        / "catalogo_visualizaciones.md"
    )
    contenido = ruta.read_text(encoding="utf-8")

    assert "no está integrado en la vista final" in contenido
    assert "no existe modelo ni vista de identificación" in contenido
    assert "No hay fotos ni estratos reales" in contenido
    assert "No se generan explicaciones visuales sintéticas" in contenido
