import pandas as pd
import pandera.pandas as pa
import pytest

from src.ui.tabular_form import validar_registro


def _registro(**cambios):
    registro = {
        "puerto": "PAITA",
        "especie": "POTA",
        "anio": 2026,
        "mes": 7,
        "toneladas": 120.5,
        "fuente": "DIREPRO",
        "fecha_descarga": "2026-12-01",
    }
    return {**registro, **cambios}


def test_formulario_admite_volumen_faltante():
    validado = validar_registro(_registro(toneladas=None))

    assert len(validado) == 1
    assert pd.isna(validado.loc[0, "toneladas"])


@pytest.mark.parametrize(
    "cambios",
    [
        {"anio": 1989},
        {"mes": 13},
        {"toneladas": -0.1},
        {"puerto": ""},
        {"fuente": ""},
        {"fecha_descarga": ""},
    ],
)
def test_formulario_rechaza_registros_fuera_del_esquema(cambios):
    with pytest.raises(pa.errors.SchemaErrors):
        validar_registro(_registro(**cambios))
