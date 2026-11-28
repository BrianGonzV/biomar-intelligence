import pytest

gpd = pytest.importorskip("geopandas")

from src.geo.loaders import CRS_GEOGRAFICO, cargar_puertos, puertos_fuera_de_peru


def test_puertos_tienen_crs_y_estan_en_peru():
    gdf = cargar_puertos()
    if gdf.empty:
        pytest.skip("data/geo/puertos.csv aun no tiene coordenadas")
    assert gdf.crs.to_string() == CRS_GEOGRAFICO
    assert puertos_fuera_de_peru(gdf).empty
    assert gdf["fuente_coordenadas"].notna().all(), "cada puerto necesita fuente de coordenadas"
