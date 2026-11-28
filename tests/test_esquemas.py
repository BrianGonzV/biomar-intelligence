import pandas as pd
import pandera.pandas as pa
import pytest

from src.data.schemas import reporte_calidad, validar


def _base():
    return pd.DataFrame({
        "puerto": ["PAITA", "PAITA"],
        "especie": ["JUREL", "JUREL"],
        "anio": [2022, 2022],
        "mes": [1, 2],
        "toneladas": [10.5, 20.0],
        "fuente": ["prueba", "prueba"],
        "fecha_descarga": ["2026-11-28", "2026-11-28"],
    })


def test_datos_validos_pasan():
    assert len(validar(_base())) == 2


def test_toneladas_negativas_fallan():
    df = _base()
    df.loc[0, "toneladas"] = -1.0
    with pytest.raises(pa.errors.SchemaErrors):
        validar(df)


def test_mes_fuera_de_rango_falla():
    df = _base()
    df.loc[0, "mes"] = 13
    with pytest.raises(pa.errors.SchemaErrors):
        validar(df)


def test_duplicados_fallan():
    df = pd.concat([_base(), _base().iloc[[0]]], ignore_index=True)
    with pytest.raises(pa.errors.SchemaErrors):
        validar(df)


def test_reporte_calidad_cuenta_duplicados():
    df = pd.concat([_base(), _base().iloc[[0]]], ignore_index=True)
    assert reporte_calidad(df)["duplicados_por_clave"] == 1
