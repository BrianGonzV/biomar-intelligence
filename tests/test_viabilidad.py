import pandas as pd

from src.data.viabilidad import racha_maxima, tabla_viabilidad


def _serie(puerto, saltar=None):
    filas = []
    for i, per in enumerate(pd.period_range("2019-01", "2022-12", freq="M")):
        if saltar and (per.year, per.month) == saltar:
            continue
        filas.append({"puerto": puerto, "especie": "POTA", "anio": per.year, "mes": per.month, "toneladas": float(i + 1)})
    return filas


def test_racha_maxima():
    p = pd.period_range("2020-01", periods=5, freq="M").tolist() + [pd.Period("2020-08", "M")]
    assert racha_maxima(p) == 5


def test_serie_completa_cumple_y_con_hueco_no():
    df = pd.DataFrame(_serie("A") + _serie("B", saltar=(2020, 6)))
    t = tabla_viabilidad(df, ["puerto", "especie"]).set_index("puerto")
    assert bool(t.loc["A", "cumple_minimo"]) and t.loc["A", "racha_continua"] == 48
    assert not bool(t.loc["B", "cumple_minimo"]) and t.loc["B", "huecos"] == 1


def test_agregar_por_especie_suma_puertos():
    df = pd.DataFrame(_serie("A") + _serie("B", saltar=(2020, 6)))
    t = tabla_viabilidad(df, ["especie"])
    assert t.loc[0, "racha_continua"] == 48  # el mes que falta en B lo cubre A
