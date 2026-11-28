import pandas as pd

from src.data.ingest_tabular import a_largo, consolidar, leer_csv_con_miles, normalizar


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


def test_csv_con_coma_de_miles(tmp_path):
    ruta = tmp_path / "x.csv"
    ruta.write_text(
        "FECHA_CORTE,PUNTO,ESPECIE,VOLUMEN,UNIDAD\r\n"
        "20260731,DPA A,Pota,3,027.378,TMB\r\n"
        "20260731,DPA A,Jurel,2.850,TMB\r\n"
        "20260731,DPA B,Merluza,,TMB\r\n"
        "20260731,DPA B,Pota,1,234,567.5,TMB\r\n", encoding="utf-8")
    df = leer_csv_con_miles(ruta, "VOLUMEN")
    assert df["VOLUMEN"].tolist() == ["3027.378", "2.850", "", "1234567.5"]


def test_fecha_unica_y_unir_nombres_repetidos():
    crudo = pd.DataFrame({
        "F": ["20260731", "20260731", "20260630"],
        "P": ["DPA A", "DPA A", "DPA A"],
        "E": ["Tiburon azul", "Tiburon Azul", "Pota"],
        "V": ["1.5", "2.0", ""],
        "PROV": ["Talara"] * 3,
    })
    cfg = {"fecha": {"columna": "F", "formato": "%Y%m%d"},
           "columnas": {"P": "puerto", "E": "especie", "V": "toneladas"},
           "extras": {"PROV": "provincia"}, "fuente": "prueba", "fecha_descarga": "2026-11-28"}
    out = normalizar(crudo, cfg)
    azul = out[out["especie"] == "TIBURON AZUL"].iloc[0]
    assert (azul["anio"], azul["mes"], azul["toneladas"]) == (2026, 7, 3.5)
    pota = out[out["especie"] == "POTA"].iloc[0]
    assert pota["mes"] == 6 and pd.isna(pota["toneladas"])
    assert (out["provincia"] == "Talara").all()


def test_filas_sin_especie_se_separan(tmp_path):
    csv = tmp_path / "x.csv"
    csv.write_text("FECHA_CORTE,PUNTO,ESPECIE,VOLUMEN\r\n"
                   "20260731,DPA A,Pota,3,027.5\r\n"
                   "20260731,DPA B,,\r\n", encoding="utf-8")
    cfg = tmp_path / "cfg.yaml"
    cfg.write_text(
        "fuentes:\n"
        f"  - archivo: '{csv}'\n"
        "    formato: csv\n"
        "    numeros_con_coma_de_miles: VOLUMEN\n"
        "    fuente: prueba\n"
        "    fecha: {columna: FECHA_CORTE, formato: '%Y%m%d'}\n"
        "    columnas: {PUNTO: puerto, ESPECIE: especie, VOLUMEN: toneladas}\n",
        encoding="utf-8")
    con, sin = consolidar(cfg, devolver_descartes=True)
    assert len(con) == 1 and len(sin) == 1
    assert con.loc[0, "toneladas"] == 3027.5
    assert sin.loc[0, "puerto"] == "DPA B"
