from pathlib import Path

import pandas as pd
import pytest

from src.data.monitoreo import (
    AGREGADOS,
    Filtros,
    crear_agregados,
    filtrar,
    generar_reporte_monitoreo,
)
from src.ml.pronostico import Pronostico
from src.ui.charts import heatmap, ranking, serie_temporal


@pytest.fixture
def observaciones():
    return crear_agregados(
        pd.DataFrame(
            {
                "anio": [2024, 2025, 2025, 2025],
                "mes": [1, 1, 1, 3],
                "puerto": ["DPA PAITA", "DPA PAITA", "DPA YACILA", "DPA PAITA"],
                "especie": ["POTA"] * 4,
                "toneladas": [30.0, 60.0, 12.0, 90.0],
            }
        )
    )


def test_monitoreo_interanual_y_filtros(observaciones):
    filtros = Filtros(inicio="2025-01", fin="2025-01", puerto="DPA PAITA")
    assert len(filtrar(observaciones, filtros)) == 1
    informe = generar_reporte_monitoreo(filtros, datos=observaciones)
    assert informe.toneladas == 60
    assert informe.variacion_pct == 100
    incompleto = generar_reporte_monitoreo(
        filtros.model_copy(update={"fin": "2025-03"}), datos=observaciones
    )
    assert incompleto.observaciones[1].toneladas is None
    assert incompleto.variacion_pct is None
    with pytest.raises(ValueError):
        generar_reporte_monitoreo(
            {"inicio": "2025-03", "fin": "2025-01"}, datos=observaciones
        )


def test_graficos_con_huecos_y_bandas(observaciones):
    pred = Pronostico(
        especie="POTA",
        mes="2025-04",
        estado="estimado",
        valor=50,
        intervalo_90=(30, 70),
        baseline=40,
    )
    figura = serie_temporal(observaciones, pred)
    assert len(figura.data) == 3
    assert figura.data[1].error_y.array[0] == 20
    assert not figura.data[0].connectgaps
    matriz = heatmap(observaciones).data[0].z
    assert matriz.shape == (2, 12)
    assert pd.isna(matriz[1, 1])
    assert list(ranking(observaciones, "puerto").data[0].y) == [
        "DPA YACILA",
        "DPA PAITA",
    ]


def test_filtros_persisten_al_cambiar_de_panel():
    from streamlit.testing.v1 import AppTest

    if not AGREGADOS.exists():
        pytest.skip("Genera los agregados primero.")
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "app.py", default_timeout=30
    ).run()
    assert not app.exception
    next(widget for widget in app.selectbox if widget.label == "Puerto").select(
        "DPA YACILA"
    ).run()
    assert "DPA YACILA" in app.metric[3].value
    app.radio[0].set_value("Mapa").run()
    assert not app.exception
    assert next(widget for widget in app.selectbox if widget.label == "Puerto").value == "DPA YACILA"
    assert app.header[0].value == "Puntos de desembarque"
    app.radio[0].set_value("Agente multimodal").run()
    assert not app.exception
    assert any("Agente multimodal BioMar" in header.value for header in app.header)
