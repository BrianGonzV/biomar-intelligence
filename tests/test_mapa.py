import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point

from src.data.monitoreo import Filtros
from src.ui.maps import (
    figura_puertos,
    resumen_cobertura,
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
    volumen = pd.Series(
        {"DPA PAITA": 0.0, "PDP PRIVADO 1": 10.0}, dtype="float64"
    )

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
