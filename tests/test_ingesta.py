import pandas as pd

from src.data.ingest_tabular import a_largo, normalizar


def test_a_largo_convierte_meses_en_filas():
    df = pd.DataFrame({"Puerto": ["PAITA"], "Ene": [5.0], "Feb": [7.0]})
    largo = a_largo(df, ["Ene", "Feb"], ["Puerto"])
    assert sorted(largo["mes"].tolist()) == [1, 2]
    assert largo["toneladas"].sum() == 12.0


def test_normalizar_formato_largo():
    crudo = pd.DataFrame({"P": [" paita "], "E": ["jurel"], "A": [2022], "M": [3], "T": ["12,5x"]})
    cfg = {"columnas": {"P": "puerto", "E": "especie", "A": "anio", "M": "mes", "T": "toneladas"},
           "fuente": "prueba", "fecha_descarga": "2026-11-28"}
    out = normalizar(crudo, cfg)
    assert out.loc[0, "puerto"] == "PAITA"
    assert pd.isna(out.loc[0, "toneladas"])
