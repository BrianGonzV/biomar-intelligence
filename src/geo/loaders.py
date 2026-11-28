"""Capa geoespacial base (E1-P1-08).

Las coordenadas NO estan puestas aqui: se leen de data/geo/puertos.csv, que
debes llenar con coordenadas tomadas de una fuente oficial (anotando cual).
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
CRS_GEOGRAFICO = "EPSG:4326"
CRS_METRICO_PERU = "EPSG:32717"  # WGS84 / UTM 17S, util para distancias en la costa norte

# Caja aproximada del territorio peruano (grados), solo para detectar errores groseros.
LAT_MIN, LAT_MAX = -18.5, 0.1
LON_MIN, LON_MAX = -81.5, -68.5


def cargar_puertos(ruta: Path | None = None) -> gpd.GeoDataFrame:
    ruta = ruta or RAIZ / "data" / "geo" / "puertos.csv"
    df = pd.read_csv(ruta)
    df = df.dropna(subset=["latitud", "longitud"])
    return gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["longitud"], df["latitud"]),
        crs=CRS_GEOGRAFICO,
    )


def puertos_fuera_de_peru(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    dentro = (
        gdf["latitud"].between(LAT_MIN, LAT_MAX) & gdf["longitud"].between(LON_MIN, LON_MAX)
    )
    return gdf[~dentro]


def cargar_limites(ruta: Path) -> gpd.GeoDataFrame:
    """Lee limites regionales (shapefile o GeoJSON) y los pasa a EPSG:4326."""
    gdf = gpd.read_file(ruta)
    if gdf.crs is None:
        raise ValueError("El archivo de limites no declara CRS; revisa la fuente.")
    return gdf.to_crs(CRS_GEOGRAFICO)
