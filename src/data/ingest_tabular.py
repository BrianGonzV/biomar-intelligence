"""Ingesta y consolidacion v1 (E1-P1-04).

Lee los archivos listados en configs/ingesta.yaml, los pasa al formato
estandar (puerto, especie, anio, mes, toneladas) y guarda un parquet.

Uso:  uv run python -m src.data.ingest_tabular
"""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pandas as pd
import yaml

from src.data.schemas import reporte_calidad, validar

RAIZ = Path(__file__).resolve().parents[2]
MESES = {
    "ENERO": 1, "FEBRERO": 2, "MARZO": 3, "ABRIL": 4, "MAYO": 5, "JUNIO": 6,
    "JULIO": 7, "AGOSTO": 8, "SETIEMBRE": 9, "SEPTIEMBRE": 9, "OCTUBRE": 10,
    "NOVIEMBRE": 11, "DICIEMBRE": 12,
    "ENE": 1, "FEB": 2, "MAR": 3, "ABR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AGO": 8, "SET": 9, "SEP": 9, "OCT": 10, "NOV": 11, "DIC": 12,
}
CLAVES = ["puerto", "especie", "anio", "mes"]


def _leer_texto(ruta: Path) -> str:
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return ruta.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"no se pudo leer {ruta}")


def leer_csv_con_miles(ruta: Path, columna_numerica: str) -> pd.DataFrame:
    """Lee un CSV donde una columna numerica usa coma de miles SIN comillas.

    Ejemplo real (datos abiertos de Piura): ...,Pota,3,027.378,Toneladas...
    Esa fila trae una coma de mas y pandas la rechaza. Aqui se vuelven a unir
    los pedazos de esa columna (3 + 027.378 -> 3027.378).
    """
    lineas = [ln for ln in _leer_texto(ruta).splitlines() if ln.strip()]
    cab = lineas[0].split(",")
    n, idx = len(cab), cab.index(columna_numerica)
    filas = []
    for ln in lineas[1:]:
        p = ln.split(",")
        extra = len(p) - n
        if extra > 0:
            p = p[:idx] + ["".join(p[idx: idx + extra + 1])] + p[idx + extra + 1:]
        elif extra < 0:
            p = p + [""] * (-extra)
        filas.append(p)
    return pd.DataFrame(filas, columns=cab)


def _leer(ruta: Path, formato: str, hoja=0, miles: str | None = None) -> pd.DataFrame:
    if formato == "csv":
        if miles:
            return leer_csv_con_miles(ruta, miles)
        try:
            return pd.read_csv(ruta, encoding="utf-8")
        except UnicodeDecodeError:
            return pd.read_csv(ruta, encoding="latin-1")
    if formato == "xlsx":
        return pd.read_excel(ruta, sheet_name=hoja)
    raise ValueError(f"formato no soportado: {formato}")


def a_largo(df: pd.DataFrame, columnas_mes: list[str], id_cols: list[str]) -> pd.DataFrame:
    """Pasa una tabla con un mes por columna (ENE, FEB...) a formato largo."""
    largo = df.melt(id_vars=id_cols, value_vars=columnas_mes,
                    var_name="mes_txt", value_name="toneladas")
    largo["mes"] = largo["mes_txt"].astype(str).str.strip().str.upper().map(MESES)
    return largo.drop(columns="mes_txt")


def normalizar(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    if cfg.get("meses_en_columnas"):
        ids = list(cfg["columnas"].keys())
        df = a_largo(df, cfg["meses_en_columnas"], ids)
    if cfg.get("fecha"):  # una sola columna de fecha, p. ej. 20260731
        f = pd.to_datetime(df[cfg["fecha"]["columna"]].astype(str).str.strip(),
                           format=cfg["fecha"].get("formato"), errors="coerce")
        df = df.assign(anio=f.dt.year, mes=f.dt.month)
    extras = cfg.get("extras", {})
    df = df.rename(columns={**cfg["columnas"], **extras})
    for col, valor in cfg.get("constantes", {}).items():
        df[col] = valor
    df["puerto"] = df["puerto"].astype(str).str.strip().str.upper()
    df["especie"] = df["especie"].astype(str).str.strip().str.upper()
    df["toneladas"] = pd.to_numeric(df["toneladas"].replace("", None), errors="coerce")
    df = df.dropna(subset=["anio", "mes"]).astype({"anio": int, "mes": int})
    df["fuente"] = cfg["fuente"]
    df["fecha_descarga"] = str(cfg.get("fecha_descarga", date.today()))
    cols_extra = list(extras.values())
    # Si dos filas quedan con la misma clave (por ejemplo "Tiburon azul" y "Tiburon Azul"),
    # se suman; un faltante junto a un dato no cuenta como cero.
    agg = {"toneladas": lambda s: s.sum(min_count=1), "fuente": "first",
           "fecha_descarga": "first", **{c: "first" for c in cols_extra}}
    out = df.groupby(CLAVES, as_index=False, dropna=False).agg(agg)
    return out[CLAVES + ["toneladas", "fuente", "fecha_descarga"] + cols_extra]


def consolidar(config: Path, devolver_descartes: bool = False):
    """Lee todas las fuentes. Las filas sin especie (puntos de desembarque que ese mes
    no registraron ninguna especie ni volumen) no entran a la tabla principal: se
    devuelven aparte si devolver_descartes=True."""
    with open(config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    partes = []
    for fuente in (cfg.get("fuentes") or []):
        ruta = RAIZ / fuente["archivo"]
        if not ruta.exists():
            print(f"[aviso] no existe {ruta}, se omite")
            continue
        crudo = _leer(ruta, fuente["formato"], fuente.get("hoja", 0),
                      fuente.get("numeros_con_coma_de_miles"))
        partes.append(normalizar(crudo, fuente))
    if not partes:
        raise SystemExit("No se leyo ningun archivo. Revisa configs/ingesta.yaml")
    todo = pd.concat(partes, ignore_index=True)
    vacia = todo["especie"].str.strip().isin(["", "NAN", "NONE"])
    con_especie, sin_especie = todo[~vacia].reset_index(drop=True), todo[vacia].reset_index(drop=True)
    return (con_especie, sin_especie) if devolver_descartes else con_especie


def main() -> None:
    df, sin_especie = consolidar(RAIZ / "configs" / "ingesta.yaml", devolver_descartes=True)
    print(f"filas sin especie ni volumen (punto sin registro ese mes): {len(sin_especie)}")
    print(reporte_calidad(df))
    df = validar(df)
    carpeta = RAIZ / "data" / "processed"
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(carpeta / "desembarques.parquet", index=False)
    cols = [c for c in sin_especie.columns if c not in ("especie", "toneladas")]
    sin_especie[cols].to_csv(carpeta / "puntos_mes_sin_especie.csv", index=False)
    print(f"guardado: {carpeta / 'desembarques.parquet'} ({len(df)} filas)")
    print(f"guardado: {carpeta / 'puntos_mes_sin_especie.csv'} ({len(sin_especie)} filas)")


if __name__ == "__main__":
    sys.exit(main())
