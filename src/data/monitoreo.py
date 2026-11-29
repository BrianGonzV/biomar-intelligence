"""Agregados de desembarques observados y comparaciones de monitoreo."""

from pathlib import Path
from typing import Annotated

import pandas as pd
from pydantic import BaseModel, Field

RAIZ = Path(__file__).resolve().parents[2]
AGREGADOS = RAIZ / "data/aggregates/desembarques_mensuales.parquet"
Periodo = Annotated[str, Field(pattern=r"^20[0-9]{2}-(0[1-9]|1[0-2])$")]


class Filtros(BaseModel):
    inicio: Periodo
    fin: Periodo
    puerto: str | None = None
    especie: str | None = None


class ObservacionMensual(BaseModel):
    mes: str
    toneladas: float | None
    referencia_anual: float | None


class ReporteMonitoreo(BaseModel):
    filtros: Filtros
    toneladas: float | None
    referencia_anual: float | None
    variacion_pct: float | None
    observaciones: list[ObservacionMensual]
    advertencias: list[str]


def crear_agregados(datos):
    fechas = pd.to_datetime({"year": datos.anio, "month": datos.mes, "day": 1})
    return (
        datos.assign(fecha=fechas)
        .groupby(["puerto", "especie", "fecha"], as_index=False, observed=True)
        .toneladas.sum(min_count=1)
    )


def filtrar(datos, filtros):
    fechas = datos.fecha.dt.strftime("%Y-%m")
    mascara = fechas.between(filtros.inicio, filtros.fin)
    if filtros.puerto:
        mascara &= datos.puerto.eq(filtros.puerto)
    if filtros.especie:
        mascara &= datos.especie.eq(filtros.especie)
    return datos.loc[mascara]


def generar_reporte_monitoreo(periodo, *, datos=None) -> ReporteMonitoreo:
    """Compara cada mes con el mismo mes del año anterior, con cobertura visible."""
    filtros = (
        Filtros(inicio=periodo, fin=periodo)
        if isinstance(periodo, str)
        else Filtros.model_validate(periodo)
    )
    inicio, fin = pd.Timestamp(filtros.inicio), pd.Timestamp(filtros.fin)
    if fin < inicio or fin >= inicio + pd.DateOffset(years=5):
        raise ValueError("El periodo debe estar ordenado y abarcar hasta 60 meses.")
    if datos is None:
        datos = pd.read_parquet(AGREGADOS)
    meses = pd.date_range(inicio, fin, freq="MS")
    anterior = meses - pd.DateOffset(years=1)
    rango = filtros.model_copy(update={"inicio": anterior[0].strftime("%Y-%m")})
    valores = filtrar(datos, rango).groupby("fecha").toneladas.sum(min_count=1)
    actuales = valores.reindex(meses)
    previos = valores.reindex(anterior)
    comparables = actuales.notna().to_numpy() & previos.notna().to_numpy()
    advertencias = []
    if not actuales.notna().all():
        advertencias.append(
            "Hay meses sin dato. El total usa únicamente los meses observados."
        )
    if not comparables.all():
        advertencias.append(
            "La variación requiere datos en ambos periodos para todos los meses."
        )

    def numero(valor):
        return None if pd.isna(valor) else float(valor)

    total, referencia = (
        numero(actuales.sum(min_count=1)),
        numero(previos.sum(min_count=1)),
    )
    variacion = (
        (total / referencia - 1) * 100 if comparables.all() and referencia else None
    )
    return ReporteMonitoreo(
        filtros=filtros,
        toneladas=total,
        referencia_anual=referencia,
        variacion_pct=variacion,
        observaciones=[
            ObservacionMensual(
                mes=f"{mes:%Y-%m}",
                toneladas=numero(actual),
                referencia_anual=numero(previo),
            )
            for mes, actual, previo in zip(meses, actuales, previos)
        ],
        advertencias=advertencias,
    )


if __name__ == "__main__":
    AGREGADOS.parent.mkdir(parents=True, exist_ok=True)
    crear_agregados(
        pd.read_parquet(RAIZ / "data/processed/desembarques.parquet")
    ).to_parquet(AGREGADOS, index=False)
