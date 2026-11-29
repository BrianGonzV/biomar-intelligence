"""Construccion de variables temporales para el pronostico regional."""

import numpy as np
import pandas as pd

ESPECIES_OBJETIVO = (
    "POTA",
    "CONCHA DE ABANICO",
    "MERLUZA",
)

COLUMNAS_FEATURES = [
    "especie",
    "lag_1",
    "lag_2",
    "lag_3",
    "lag_6",
    "lag_12",
    "media_movil_3",
    "media_movil_6",
    "mes_sin",
    "mes_cos",
]
VARIABLES_EXTERNAS = ["anomalia_nino12_lag2", "bandera_veda"]


def crear_variables_temporales(
    df: pd.DataFrame,
    especies: tuple[str, ...] = ESPECIES_OBJETIVO,
    *,
    hasta: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Agrega desembarques por especie y mes y construye variables sin fuga."""

    columnas_requeridas = {"especie", "anio", "mes", "toneladas"}
    faltantes = columnas_requeridas - set(df.columns)

    if faltantes:
        raise ValueError(f"Faltan columnas requeridas: {sorted(faltantes)}")

    datos = df.copy()
    datos["especie"] = datos["especie"].str.strip().str.upper()
    datos["fecha"] = pd.to_datetime(
        {
            "year": datos["anio"],
            "month": datos["mes"],
            "day": 1,
        },
        errors="raise",
    )

    datos = datos[datos["especie"].isin(especies)].copy()

    especies_encontradas = set(datos["especie"].unique())
    especies_ausentes = set(especies) - especies_encontradas

    if especies_ausentes:
        raise ValueError(
            f"No se encontraron estas especies: {sorted(especies_ausentes)}"
        )

    regional = datos.groupby(["especie", "fecha"])["toneladas"].sum(min_count=1)

    resultados = []

    for especie in especies:
        serie = regional.xs(especie, level="especie").sort_index()

        meses = pd.date_range(
            start=serie.index.min(),
            end=hasta if hasta is not None else serie.index.max(),
            freq="MS",
        )

        serie = serie.reindex(meses)
        variables = pd.DataFrame(index=meses)

        variables["especie"] = especie
        variables["toneladas"] = serie

        for rezago in (1, 2, 3, 6, 12):
            variables[f"lag_{rezago}"] = serie.shift(rezago)

        serie_anterior = serie.shift(1)

        variables["media_movil_3"] = serie_anterior.rolling(
            window=3, min_periods=3
        ).mean()

        variables["media_movil_6"] = serie_anterior.rolling(
            window=6, min_periods=6
        ).mean()

        numero_mes = variables.index.month

        variables["mes_sin"] = np.sin(2 * np.pi * numero_mes / 12)

        variables["mes_cos"] = np.cos(2 * np.pi * numero_mes / 12)

        variables.index.name = "fecha"
        resultados.append(variables.reset_index())

    resultado = pd.concat(resultados, ignore_index=True)

    return resultado.sort_values(["especie", "fecha"]).reset_index(drop=True)


def incorporar_variables_externas(
    datos: pd.DataFrame, ambiente: pd.DataFrame, vedas: pd.DataFrame
) -> pd.DataFrame:
    """Cruza la anomalía de hace dos meses y las vedas anunciadas antes del objetivo."""
    clima = ambiente.assign(
        fecha=pd.to_datetime(ambiente["fecha"]) + pd.offsets.MonthBegin(2)
    ).rename(columns={"anomalia_nino12": "anomalia_nino12_lag2"})
    resultado = datos.merge(
        clima[["fecha", "anomalia_nino12_lag2"]],
        on="fecha",
        how="left",
        validate="many_to_one",
    )
    resultado["bandera_veda"] = np.nan
    for veda in vedas.itertuples(index=False):
        # Sin fecha final solo se acredita el mes de inicio.
        fin = (
            pd.Timestamp(veda.fin) if pd.notna(veda.fin) else pd.Timestamp(veda.inicio)
        )
        coincide = (
            resultado["especie"].eq(veda.especie)
            & resultado["fecha"].gt(pd.Timestamp(veda.publicacion))
            & (resultado["fecha"] + pd.offsets.MonthEnd()).ge(pd.Timestamp(veda.inicio))
            & resultado["fecha"].le(fin)
        )
        resultado.loc[coincide, "bandera_veda"] = 1.0
    return resultado
