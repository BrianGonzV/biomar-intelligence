import json

import geopandas as gpd
import pandas as pd
import plotly.graph_objects as go
import pytest
from shapely.geometry import Point

from src.data.monitoreo import Filtros
from src.ui.maps import (
    figura_comparacion,
    figura_mapa_informe,
    figura_puertos,
    figura_puertos_mensual,
    html_mapa_offline,
    mapa_columnas_3d,
    png_mapa_informe,
    resumen_cobertura,
    series_mensuales,
    tabla_puertos,
    volumen_por_puerto,
)


@pytest.fixture
def geografia():
    return gpd.GeoDataFrame(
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


def test_volumen_por_puerto_conserva_ceros_y_omite_filtro_de_puerto():
    datos = pd.DataFrame(
        {
            "puerto": ["DPA PAITA", "DPA PAITA", "DPA YACILA"],
            "especie": ["POTA", "POTA", "POTA"],
            "fecha": pd.to_datetime(["2025-01-01", "2025-01-01", "2025-01-01"]),
            "toneladas": [0.0, 0.0, 12.0],
        }
    )
    filtros = Filtros(
        inicio="2025-01", fin="2025-01", puerto="DPA PAITA", especie="POTA"
    )

    resultado = volumen_por_puerto(datos, filtros)

    assert resultado.to_dict() == {"DPA PAITA": 0.0, "DPA YACILA": 12.0}


def test_tabla_y_cobertura_distinguen_cero_de_ausencia(geografia):
    volumen = pd.Series({"DPA PAITA": 0.0, "PDP PRIVADO 1": 10.0}, dtype="float64")

    tabla = tabla_puertos(volumen, geografia)
    cero = tabla.set_index("puerto").loc["DPA PAITA"]
    ausente = tabla.set_index("puerto").loc["DPA YACILA"]
    resumen = resumen_cobertura(tabla)

    assert cero.toneladas == 0
    assert cero.estado_dato == "observado"
    assert bool(cero.ubicado)
    assert pd.isna(ausente.toneladas)
    assert ausente.estado_dato == "sin_datos"
    assert resumen.toneladas_total == 10
    assert resumen.toneladas_ubicadas == 0
    assert resumen.toneladas_sin_ubicacion == 10
    assert resumen.porcentaje_ubicado == 0
    assert resumen.puertos_ubicados == 1
    assert resumen.puertos_sin_ubicacion == ["PDP PRIVADO 1"]


def test_cobertura_sin_volumen_no_devuelve_porcentaje(geografia):
    tabla = tabla_puertos(pd.Series(dtype="float64"), geografia)

    resumen = resumen_cobertura(tabla)

    assert resumen.toneladas_total is None
    assert resumen.toneladas_ubicadas is None
    assert resumen.toneladas_sin_ubicacion is None
    assert resumen.porcentaje_ubicado is None
    assert resumen.puertos_ubicados == 0
    assert resumen.puertos_sin_ubicacion == []


def test_cobertura_con_ceros_observados(geografia):
    tabla = tabla_puertos(pd.Series({"DPA PAITA": 0.0}), geografia)

    resumen = resumen_cobertura(tabla)

    assert resumen.toneladas_total == 0
    assert resumen.toneladas_ubicadas == 0
    assert resumen.porcentaje_ubicado is None
    assert resumen.puertos_ubicados == 1


@pytest.mark.parametrize("valor", [-1.0, float("inf"), float("-inf")])
def test_tabla_rechaza_metricas_invalidas(geografia, valor):
    with pytest.raises(ValueError, match="finitas y no negativas"):
        tabla_puertos(pd.Series({"DPA PAITA": valor}), geografia)


def test_tabla_rechaza_puertos_geograficos_duplicados(geografia):
    duplicada = pd.concat([geografia, geografia.iloc[[0]]], ignore_index=True)
    duplicada = gpd.GeoDataFrame(duplicada, geometry="geometry", crs=geografia.crs)

    with pytest.raises(ValueError, match="puertos únicos"):
        tabla_puertos(pd.Series(dtype="float64"), duplicada)


def test_resumen_rechaza_volumen_negativo():
    tabla = pd.DataFrame(
        {"puerto": ["DPA PAITA"], "toneladas": [-1.0], "ubicado": [True]}
    )

    with pytest.raises(ValueError, match="finitas y no negativas"):
        resumen_cobertura(tabla)


def test_figura_separa_volumen_positivo_cero_y_sin_datos(geografia):
    volumen = pd.Series({"DPA PAITA": 12.0, "DPA YACILA": 0.0})

    figura = figura_puertos(geografia, volumen)

    por_nombre = {traza.name: traza for traza in figura.data}
    assert set(por_nombre) == {
        "Volumen desembarcado",
        "Cero TMB observadas",
    }
    assert list(por_nombre["Cero TMB observadas"].text) == ["DPA YACILA"]

    figura_sin_datos = figura_puertos(geografia, pd.Series(dtype="float64"))
    assert {traza.name for traza in figura_sin_datos.data} == {
        "Sin datos para estos filtros"
    }


@pytest.fixture
def datos_mensuales():
    return pd.DataFrame(
        {
            "puerto": [
                "DPA PAITA",
                "DPA PAITA",
                "DPA YACILA",
                "PDP PRIVADO 1",
                "DPA PAITA",
            ],
            "especie": ["POTA", "POTA", "POTA", "POTA", "MERLUZA"],
            "fecha": pd.to_datetime(
                ["2025-01-01", "2025-03-01", "2025-01-01", "2025-01-01", "2025-01-01"]
            ),
            "toneladas": [10.0, 0.0, 30.0, 60.0, 1000.0],
        }
    )


def test_series_comparan_sin_perder_huecos_y_sin_exigir_coordenadas(datos_mensuales):
    filtros = Filtros(
        inicio="2025-01", fin="2025-03", especie="POTA", puerto="DPA YACILA"
    )
    tabla = series_mensuales(datos_mensuales, filtros, ["DPA PAITA", "PDP PRIVADO 1"])
    paita = tabla.loc[tabla.puerto.eq("DPA PAITA"), "toneladas"].tolist()
    privado = tabla.loc[tabla.puerto.eq("PDP PRIVADO 1"), "toneladas"].tolist()
    assert paita[0] == 10 and pd.isna(paita[1]) and paita[2] == 0
    assert privado[0] == 60 and pd.isna(privado[1]) and pd.isna(privado[2])
    figura = figura_comparacion(datos_mensuales, filtros, "DPA PAITA", "PDP PRIVADO 1")
    assert [traza.name for traza in figura.data] == ["DPA PAITA", "PDP PRIVADO 1"]
    assert all(not traza.connectgaps for traza in figura.data)
    assert pd.isna(figura.data[0].y[1])


def test_animacion_con_cobertura_por_mes_y_escala_fija(datos_mensuales, geografia):
    filtros = Filtros(inicio="2025-01", fin="2025-03", especie="POTA")
    figura = figura_puertos_mensual(
        datos_mensuales, filtros, geografia, fuente="Fuente"
    )
    enero, febrero, marzo = figura.frames
    assert [f.name for f in figura.frames] == ["2025-01", "2025-02", "2025-03"]
    assert list(enero.data[0].text) == ["DPA PAITA", "DPA YACILA"]
    assert "40.0 %" in enero.layout.annotations[0].text
    assert "60.0 TMB" in enero.layout.annotations[0].text
    assert "no disponible" in febrero.layout.annotations[0].text
    assert list(febrero.data[2].text) == ["DPA PAITA", "DPA YACILA"]
    assert list(marzo.data[1].text) == ["DPA PAITA"]
    assert enero.data[0].marker.sizeref == marzo.data[0].marker.sizeref
    assert len(figura.layout.sliders[0].steps) == 3


def test_comparacion_y_animacion_rechazan_periodos_o_puertos_invalidos(
    datos_mensuales, geografia
):
    filtros = Filtros(inicio="2025-01", fin="2025-03")
    with pytest.raises(ValueError, match="distintos"):
        figura_comparacion(datos_mensuales, filtros, "DPA PAITA", "DPA PAITA")
    inverso = Filtros(inicio="2025-03", fin="2025-01")
    with pytest.raises(ValueError, match="periodo"):
        figura_puertos_mensual(datos_mensuales, inverso, geografia)


def test_exportacion_offline_integra_animacion_y_biblioteca(
    datos_mensuales, geografia, monkeypatch
):
    import socket

    def sin_red(*args, **kwargs):
        raise AssertionError("La exportación intentó conectarse a la red")

    monkeypatch.setattr(socket.socket, "connect", sin_red)
    filtros = Filtros(inicio="2025-01", fin="2025-03", especie="POTA")
    figura = figura_puertos_mensual(datos_mensuales, filtros, geografia)
    html = html_mapa_offline(figura)

    assert "Plotly.newPlot" in html and "Plotly.addFrames" in html
    assert "2025-01" in html and "2025-03" in html
    assert "connect-src 'none'" in html
    assert "<script src=" not in html


def test_exportacion_rechaza_capas_que_requieren_mapa_externo():
    figura = go.Figure(go.Scattergeo(lon=[-81], lat=[-5]))
    with pytest.raises(ValueError, match="scatter"):
        html_mapa_offline(figura)


def test_columnas_sin_tiles_y_cobertura_de_puertos_no_ubicados(geografia):
    volumen = pd.Series({"DPA PAITA": 10.0, "DPA YACILA": 0.0, "PRIVADO": 30.0})
    mapa, cobertura, faltantes = mapa_columnas_3d(geografia, volumen)
    serializado = json.loads(mapa.to_json())
    assert serializado.get("mapStyle") is None
    assert len(serializado["layers"]) == 1
    capa = serializado["layers"][0]
    assert capa["@@type"] == "ColumnLayer"
    assert [fila["puerto"] for fila in capa["data"]] == ["DPA PAITA"]
    assert cobertura.porcentaje_ubicado == 25
    assert faltantes.puerto.tolist() == ["PRIVADO"]


def test_columnas_rechazan_coordenadas_ausentes(geografia):
    geografia.loc[0, "latitud"] = float("nan")
    with pytest.raises(ValueError, match="Coordenadas inválidas"):
        mapa_columnas_3d(geografia, pd.Series(dtype="float64"))


def test_mapa_informe_muestra_filtros_y_cobertura(datos_mensuales, geografia):
    filtros = Filtros(inicio="2025-01", fin="2025-01", especie="POTA")
    figura = figura_mapa_informe(datos_mensuales, filtros, geografia, fuente="DIREPRO")
    assert "POTA" in figura.layout.title.text
    assert "2025-01" in figura.layout.title.text
    texto = figura.layout.annotations[0].text
    assert "DIREPRO" in texto and "40.0 %" in texto and "60.0 TMB" in texto
    with pytest.raises(ValueError, match="fuente"):
        figura_mapa_informe(datos_mensuales, filtros, geografia, fuente=" ")


def test_png_de_informe_rechaza_animacion_y_usa_dimensiones_fijas(
    datos_mensuales, geografia, monkeypatch
):
    filtros = Filtros(inicio="2025-01", fin="2025-03")
    animada = figura_puertos_mensual(datos_mensuales, filtros, geografia)
    with pytest.raises(ValueError, match="estática"):
        png_mapa_informe(animada)
    figura = figura_mapa_informe(datos_mensuales, filtros, geografia, fuente="DIREPRO")
    recibido = {}

    def exportar(entrada, **opciones):
        recibido.update(opciones)
        assert entrada is figura
        return b"png"

    monkeypatch.setattr("src.ui.maps.pio.to_image", exportar)
    assert png_mapa_informe(figura) == b"png"
    assert recibido == {"format": "png", "width": 1200, "height": 800, "scale": 2}
