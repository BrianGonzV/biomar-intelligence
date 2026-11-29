"""Gráficos de los tableros de datos y ML."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from statsmodels.tsa.seasonal import STL


def mensual(datos):
    if datos.empty:
        return pd.Series(dtype="float64", index=pd.DatetimeIndex([], name="fecha"))
    return datos.groupby("fecha").toneladas.sum(min_count=1).asfreq("MS")


def serie_temporal(datos, pronostico=None):
    serie = mensual(datos)
    fig = go.Figure(
        go.Scatter(
            x=serie.index,
            y=serie,
            name="Observado",
            mode="lines+markers",
            connectgaps=False,
        )
    )
    if pronostico and pronostico.estado == "estimado":
        fecha = pd.Timestamp(pronostico.mes)
        inferior, superior = pronostico.intervalo_90
        fig.add_scatter(
            x=[fecha],
            y=[pronostico.valor],
            name="Proyección e intervalo 90 %",
            mode="markers",
            marker={"symbol": "diamond", "size": 12},
            error_y={
                "type": "data",
                "array": [superior - pronostico.valor],
                "arrayminus": [pronostico.valor - inferior],
                "symmetric": False,
            },
        )
        fig.add_scatter(
            x=[fecha],
            y=[pronostico.baseline],
            name="Baseline",
            mode="markers",
            marker={"symbol": "x", "size": 12},
        )
    return fig.update_layout(title="Desembarques mensuales", yaxis_title="TMB")


def heatmap(datos):
    serie = mensual(datos)
    tabla = pd.DataFrame(
        {"año": serie.index.year, "mes": serie.index.month, "TMB": serie.to_numpy()}
    )
    matriz = tabla.pivot(index="año", columns="mes", values="TMB").reindex(
        columns=range(1, 13)
    )
    return px.imshow(
        matriz,
        aspect="auto",
        labels={"color": "TMB"},
        title="Desembarques por año y mes",
    )


def ranking(datos, categoria):
    if categoria not in {"puerto", "especie"}:
        raise ValueError("El ranking se agrupa por puerto o por especie.")
    totales = datos.groupby(categoria).toneladas.sum(min_count=1).dropna().nlargest(10)
    return px.bar(
        totales.sort_values().rename("TMB").reset_index(),
        x="TMB",
        y=categoria,
        orientation="h",
        title=f"Ranking por {categoria}",
    )


def multiples(datos):
    especies = datos.groupby("especie").toneladas.sum(min_count=1).nlargest(6).index
    series = [
        mensual(datos.loc[datos.especie.eq(especie)])
        .rename("TMB")
        .reset_index()
        .assign(especie=especie)
        for especie in especies
    ]
    if not series:
        return go.Figure()
    return px.line(
        pd.concat(series),
        x="fecha",
        y="TMB",
        facet_col="especie",
        facet_col_wrap=3,
        title="Series por especie",
    ).update_traces(connectgaps=False)


def descomponer(datos):
    serie = mensual(datos)
    if len(serie) < 24 or serie.isna().any():
        return None
    ajuste = STL(serie, period=12, robust=True).fit()
    tabla = (
        pd.DataFrame(
            {
                "Tendencia": ajuste.trend,
                "Estacional": ajuste.seasonal,
                "Residuo": ajuste.resid,
            }
        )
        .rename_axis("fecha")
        .reset_index()
    )
    return px.line(
        tabla.melt(id_vars="fecha", var_name="Componente", value_name="TMB"),
        x="fecha",
        y="TMB",
        facet_row="Componente",
        title="Descomposición STL",
    )


def estacional(datos):
    serie = mensual(datos).dropna()
    return px.box(
        pd.DataFrame({"Mes": serie.index.month, "TMB": serie.to_numpy()}),
        x="Mes",
        y="TMB",
        title="Distribución estacional",
    )
