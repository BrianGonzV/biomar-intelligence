import pytest

gpd = pytest.importorskip("geopandas")

from src.geo.loaders import (
    CRS_GEOGRAFICO,
    LIMITE_PIURA,
    cargar_limites,
    cargar_puertos,
    puertos_fuera_de_peru,
)


def test_puertos_tienen_crs_y_estan_en_peru():
    gdf = cargar_puertos()
    if gdf.empty:
        pytest.skip("data/geo/puertos.csv aun no tiene coordenadas")
    assert gdf.crs.to_string() == CRS_GEOGRAFICO
    assert puertos_fuera_de_peru(gdf).empty
    assert gdf["fuente_coordenadas"].notna().all(), (
        "cada puerto necesita fuente de coordenadas"
    )


def test_limite_de_piura_tiene_geometria_y_crs():
    piura = cargar_limites(LIMITE_PIURA)
    assert piura.NOMBDEP.tolist() == ["PIURA"]
    assert piura.crs.to_string() == CRS_GEOGRAFICO
    assert piura.geometry.is_valid.all()
    assert not piura.geometry.is_empty.any()
