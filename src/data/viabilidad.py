"""Prueba de viabilidad (E1-P1-02): meses disponibles, huecos y racha continua.

Uso:  uv run python -m src.data.viabilidad
Escribe docs/tabla_viabilidad_*.csv
"""
from __future__ import annotations

from itertools import pairwise

import pandas as pd

MINIMO_MESES = 36


def racha_maxima(periodos) -> int:
    """Mayor cantidad de meses seguidos sin hueco."""
    p = sorted(set(periodos))
    if not p:
        return 0
    mejor = actual = 1
    for a, b in pairwise(p):
        actual = actual + 1 if (b - a).n == 1 else 1
        mejor = max(mejor, actual)
    return mejor


def tabla_viabilidad(df: pd.DataFrame, claves: list[str], minimo: int = MINIMO_MESES) -> pd.DataFrame:
    """Una fila por serie. Primero suma las toneladas de las demas dimensiones.

    Un mes sin fila o con toneladas vacias cuenta como mes SIN dato (no como cero).
    """
    base = df.dropna(subset=["toneladas"])
    serie = base.groupby(claves + ["anio", "mes"], as_index=False)["toneladas"].sum()
    serie["periodo"] = pd.to_datetime(
        {"year": serie["anio"], "month": serie["mes"], "day": 1}
    ).dt.to_period("M")
    filas = []
    for clave, g in serie.groupby(claves):
        clave = clave if isinstance(clave, tuple) else (clave,)
        per = g["periodo"]
        esperados = (per.max() - per.min()).n + 1
        filas.append({
            **dict(zip(claves, clave)),
            "desde": str(per.min()), "hasta": str(per.max()),
            "meses_con_dato": int(per.nunique()), "meses_esperados": int(esperados),
            "huecos": int(esperados - per.nunique()),
            "racha_continua": racha_maxima(per),
            "total_t": round(float(g["toneladas"].sum()), 1),
        })
    out = pd.DataFrame(filas)
    out["cumple_minimo"] = out["racha_continua"] >= minimo
    return out.sort_values(["cumple_minimo", "total_t"], ascending=False).reset_index(drop=True)


def main() -> None:
    from src.data.ingest_tabular import RAIZ, consolidar

    df = consolidar(RAIZ / "configs" / "ingesta.yaml")
    destino = RAIZ / "docs"
    for nombre, claves in [("puerto_especie", ["puerto", "especie"]),
                           ("especie", ["especie"]), ("puerto", ["puerto"])]:
        t = tabla_viabilidad(df, claves)
        t.to_csv(destino / f"tabla_viabilidad_{nombre}.csv", index=False)
        print(f"{nombre}: {len(t)} series, {int(t['cumple_minimo'].sum())} con >={MINIMO_MESES} meses continuos")


if __name__ == "__main__":
    main()
