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


def _leer(ruta: Path, formato: str, hoja=0) -> pd.DataFrame:
    if formato == "csv":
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
    df = df.rename(columns=cfg["columnas"])
    for col, valor in cfg.get("constantes", {}).items():
        df[col] = valor
    df["puerto"] = df["puerto"].astype(str).str.strip().str.upper()
    df["especie"] = df["especie"].astype(str).str.strip().str.upper()
    df["toneladas"] = pd.to_numeric(df["toneladas"], errors="coerce")
    df["fuente"] = cfg["fuente"]
    df["fecha_descarga"] = str(cfg.get("fecha_descarga", date.today()))
    cols = ["puerto", "especie", "anio", "mes", "toneladas", "fuente", "fecha_descarga"]
    return df[cols].dropna(subset=["anio", "mes"])


def consolidar(config: Path) -> pd.DataFrame:
    with open(config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    partes = []
    for fuente in (cfg.get("fuentes") or []):
        ruta = RAIZ / fuente["archivo"]
        if not ruta.exists():
            print(f"[aviso] no existe {ruta}, se omite")
            continue
        crudo = _leer(ruta, fuente["formato"], fuente.get("hoja", 0))
        partes.append(normalizar(crudo, fuente))
    if not partes:
        raise SystemExit("No se leyo ningun archivo. Revisa configs/ingesta.yaml")
    return pd.concat(partes, ignore_index=True)


def main() -> None:
    df = consolidar(RAIZ / "configs" / "ingesta.yaml")
    print(reporte_calidad(df))
    df = validar(df)
    salida = RAIZ / "data" / "processed" / "desembarques.parquet"
    salida.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(salida, index=False)
    print(f"guardado: {salida} ({len(df)} filas)")


if __name__ == "__main__":
    sys.exit(main())
