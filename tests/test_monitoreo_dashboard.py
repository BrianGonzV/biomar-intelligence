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
<<<<<<< HEAD
    assert next(widget for widget in app.selectbox if widget.label == "Puerto").value == "DPA YACILA"
    assert app.header[0].value == "Puntos de desembarque"
    app.radio[0].set_value("Agente multimodal").run()
    assert not app.exception
    assert any("Agente multimodal BioMar" in header.value for header in app.header)
=======
    assert app.session_state["filtro_puerto"] == "DPA YACILA"
    assert app.header[0].value == "Puntos de desembarque"


def test_app_mantiene_visibles_las_vistas_sin_agregado(monkeypatch, tmp_path):
    from streamlit.testing.v1 import AppTest

    import src.ui.dashboard_ml as dashboard

    monkeypatch.setattr(dashboard, "AGREGADOS", tmp_path / "faltante.parquet")
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "app.py", default_timeout=30
    ).run()

    assert not app.exception
    app.radio[0].set_value("Límites y ética").run()
    assert not app.exception
    assert app.header[0].value == "Limites y etica"


def test_vista_mapa_renderiza_con_los_componentes_compartidos(
    monkeypatch, tmp_path, observaciones
):
    import geopandas as gpd
    from shapely.geometry import Point
    from streamlit.testing.v1 import AppTest

    import src.ui.dashboard_ml as dashboard

    agregado = tmp_path / "desembarques.parquet"
    agregado.touch()
    geografia = gpd.GeoDataFrame(
        {
            "puerto": ["DPA PAITA", "DPA YACILA"],
            "provincia": ["Paita", "Paita"],
            "distrito": ["Paita", "Paita"],
            "fuente_coordenadas": ["Fuente local", "Fuente local"],
            "longitud": [-81.1, -81.2],
            "latitud": [-5.1, -5.2],
        },
        geometry=[Point(-81.1, -5.1), Point(-81.2, -5.2)],
        crs="EPSG:4326",
    )
    monkeypatch.setattr(dashboard, "AGREGADOS", agregado)
    monkeypatch.setattr(dashboard, "cargar_agregados", lambda _: observaciones)
    monkeypatch.setattr(dashboard, "cargar_puertos", lambda: geografia)
    monkeypatch.setattr(dashboard, "LIMITE_PIURA", tmp_path / "sin_limite.geojson")
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "app.py", default_timeout=30
    ).run()

    app.radio[0].set_value("Mapa").run()

    assert not app.exception
    assert app.header[0].value == "Puntos de desembarque"
    assert app.get("plotly_chart")


def test_seleccion_de_mapa_retorna_el_puerto_para_filtrado_cruzado():
    from types import SimpleNamespace

    from src.ui.dashboard_ml import _puerto_seleccionado

    evento = SimpleNamespace(
        selection=SimpleNamespace(
            points=[
                {"text": ""},
                {
                    "customdata": [
                        "Paita",
                        "Paita",
                        "Fuente",
                        12,
                        "DPA PAITA",
                    ]
                },
            ]
        )
    )

    assert _puerto_seleccionado(evento) == "DPA PAITA"
>>>>>>> c0ace0b (etapa 4)
