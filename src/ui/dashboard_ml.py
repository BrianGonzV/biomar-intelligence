"""Componentes Streamlit que comparten filtros de desembarque y pronóstico."""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from st_aggrid import AgGrid

from src.core.escenario_ml import escenario_ml
from src.data.monitoreo import AGREGADOS, Filtros, filtrar, generar_reporte_monitoreo
from src.geo.loaders import LIMITE_PIURA, cargar_limites, cargar_puertos
from src.geo.maps import mapa_puertos_png
from src.ml.features import ESPECIES_OBJETIVO
from src.ml.pronostico import (
    RAIZ,
    RUTA_MODELO,
    explicar_pronostico,
    leer_archivo,
    pronosticar_desembarque,
)
from src.ui import charts


@st.cache_data(show_spinner=False)
def cargar_agregados(modificacion):
    return pd.read_parquet(AGREGADOS)


@st.cache_data(show_spinner=False)
def cargar_resultados(modificacion):
    return json.loads((RAIZ / "eval/ml/resultados.json").read_text(encoding="utf-8"))


def panel_filtros():
    if not AGREGADOS.exists():
        st.error("Genera el agregado con uv run python -m src.data.monitoreo.")
        st.stop()
    datos = cargar_agregados(AGREGADOS.stat().st_mtime_ns)
    fechas = sorted(datos.fecha.dt.strftime("%Y-%m").unique())
    puerto = st.sidebar.selectbox(
        "Puerto",
        [None, *sorted(datos.puerto.unique())],
        format_func=lambda p: p or "Todos los puertos",
    )
    especie = st.sidebar.selectbox(
        "Especie",
        [None, *sorted(datos.especie.unique())],
        format_func=lambda e: e or "Todas las especies",
    )
    futuro = (pd.Timestamp(fechas[-1]) + pd.offsets.MonthBegin()).strftime("%Y-%m")
    inicio, fin = st.sidebar.select_slider(
        "Periodo", [*fechas, futuro], value=(fechas[0], fechas[-1])
    )
    return (
        Filtros(inicio=inicio, fin=fin, puerto=puerto, especie=especie),
        datos,
        fechas[-1],
    )


def _grafico(fig, fin):
    fig.add_annotation(
        text=f"DIREPRO Piura · hasta {fin}",
        x=1,
        y=-0.17,
        xref="paper",
        yref="paper",
        xanchor="right",
        showarrow=False,
    )
    fig.update_layout(margin={"b": 100})
    st.plotly_chart(fig, width="stretch")


def _tmb(valor):
    return "Sin dato" if valor is None else f"{valor:,.1f} TMB"


def desembarques(filtros, datos, corte):
    st.header("Desembarques")
    filtrado = filtrar(datos, filtros)
    puntual = generar_reporte_monitoreo(
        filtros.model_copy(update={"inicio": filtros.fin}), datos=datos
    )
    serie = charts.mensual(filtrado).dropna()
    puertos = filtrado.groupby("puerto").toneladas.sum(min_count=1).dropna()
    columnas = st.columns(4)
    columnas[0].metric(f"Volumen {filtros.fin}", _tmb(puntual.toneladas))
    columnas[1].metric(
        "Variación interanual",
        "Sin dato"
        if puntual.variacion_pct is None
        else f"{puntual.variacion_pct:+.1f} %",
    )
    columnas[2].metric(
        "Mes pico", serie.idxmax().strftime("%Y-%m") if len(serie) else "Sin dato"
    )
    columnas[3].metric("Puerto líder", puertos.idxmax() if len(puertos) else "Sin dato")
    estimacion = None
    if (
        filtros.especie in ESPECIES_OBJETIVO
        and filtros.puerto is None
        and filtros.fin > corte
    ):
        estimacion = pronosticar_desembarque(filtros.especie, filtros.fin)
        for aviso in estimacion.advertencias:
            st.caption(aviso)
    _grafico(charts.serie_temporal(filtrado, estimacion), corte)
    if filtrado.toneladas.notna().any():
        _grafico(charts.heatmap(filtrado), corte)
        for categoria in ("puerto", "especie"):
            _grafico(charts.ranking(filtrado, categoria), corte)
        _grafico(charts.multiples(filtrado), corte)
        _grafico(charts.estacional(filtrado), corte)
        stl = charts.descomponer(filtrado)
        if stl is None:
            st.caption("STL requiere al menos 24 meses consecutivos con dato.")
        else:
            _grafico(stl, corte)
    else:
        st.info("No hay observaciones para estos filtros.")


def pronostico(filtros, datos, corte):
    st.header("Pronóstico experimental")
    especie = filtros.especie or st.selectbox("Especie piloto", ESPECIES_OBJETIVO)
    resultado = pronosticar_desembarque(especie, filtros.fin, filtros.puerto)
    if resultado.estado != "estimado":
        st.info(" ".join(resultado.advertencias))
        return
    columnas = st.columns(3)
    columnas[0].metric("Proyección regional", _tmb(resultado.valor))
    columnas[1].metric("Baseline regional", _tmb(resultado.baseline))
    columnas[2].metric(
        "Promedio histórico regional", _tmb(resultado.referencia_historica.promedio)
    )
    for aviso in resultado.advertencias:
        st.caption(aviso)
    if resultado.referencia_puerto:
        st.write(
            f"Referencia histórica de {filtros.puerto}: {_tmb(resultado.referencia_puerto.promedio)}"
        )
    anterior = (pd.Timestamp(filtros.fin) - pd.offsets.MonthBegin()).strftime("%Y-%m")
    seleccion = filtros.model_copy(
        update={"especie": especie, "puerto": None, "fin": anterior}
    )
    _grafico(charts.serie_temporal(filtrar(datos, seleccion), resultado), corte)
    with st.expander("Explicación local y escenario ambiental"):
        shap = (
            explicar_pronostico(especie, filtros.fin)
            .sort_values()
            .rename_axis("Variable")
        )
        st.plotly_chart(
            px.bar(shap.reset_index(), x="SHAP (TMB)", y="Variable", orientation="h"),
            width="stretch",
        )
        clima = leer_archivo(RUTA_MODELO)["fondo_shap"].anomalia_nino12_lag2
        anomalia = st.slider(
            "Anomalía de Niño 1+2 de dos meses antes (°C)",
            float(clima.min()),
            float(clima.max()),
            step=0.01,
        )
        alternativo = pronosticar_desembarque(
            especie, filtros.fin, filtros.puerto, anomalia_escenario=anomalia
        )
        st.write(f"Proyección regional en el escenario: {_tmb(alternativo.valor)}")
    tabla = pd.DataFrame(
        [
            resultado.model_dump(
                exclude={"advertencias", "referencia_historica", "referencia_puerto"}
            )
        ]
    )
    AgGrid(tabla, height=125, theme="streamlit")
    st.download_button(
        "Descargar pronóstico CSV",
        tabla.to_csv(index=False),
        "pronostico.csv",
        "text/csv",
    )


def laboratorio(filtros, datos, corte):
    st.header("Laboratorio ML")
    ruta = RAIZ / "eval/ml/resultados.json"
    if not ruta.exists():
        st.info(
            "El informe de evaluación se genera con uv run python -m src.ml.entrenar."
        )
        return
    informe = cargar_resultados(ruta.stat().st_mtime_ns)
    elegido = informe["modelo_elegido"]
    if filtros.puerto:
        st.info(
            "El test mide el error regional. Selecciona todos los puertos para consultar sus métricas."
        )
        return
    resumen, filas = [], []
    for modelo, datos_modelo in informe["modelos"].items():
        metricas = datos_modelo["metricas"]["test"]
        ic = informe["bootstrap"].get(modelo, {}).get("ic95")
        resumen.append(
            {
                "Modelo": modelo,
                "MAE (TMB)": metricas["mae"],
                "RMSE (TMB)": metricas["rmse"],
                "IC 95 % ΔMAE": ic,
            }
        )
        filas.extend(
            dict(fila, modelo=modelo)
            for fila in datos_modelo["predicciones"]
            if fila["particion"] == "test"
            and filtros.inicio <= fila["fecha"] <= filtros.fin
            and (not filtros.especie or fila["especie"] == filtros.especie)
        )
    st.caption("Métricas globales del test regional · agosto 2025 a julio 2026")
    st.dataframe(resumen)
    st.dataframe(
        [
            {"Nominal": nivel, **cobertura}
            for nivel, cobertura in informe["modelos"][elegido]["metricas"]["test"][
                "cobertura"
            ].items()
        ]
    )
    if not filas:
        st.info("No hay predicciones del test para estos filtros.")
        return
    tabla = pd.DataFrame(filas)
    _grafico(
        px.scatter(
            tabla,
            x="toneladas",
            y="prediccion",
            color="modelo",
            facet_col="especie",
            title="Real frente a predicho (TMB)",
        ),
        corte,
    )
    _grafico(
        px.scatter(
            tabla,
            x="fecha",
            y="residuo",
            color="modelo",
            facet_col="especie",
            title="Residuos mensuales (TMB)",
        ),
        corte,
    )
    errores = tabla.loc[tabla.modelo.eq(elegido)].assign(
        error=lambda t: t.residuo.abs()
    )
    matriz = errores.pivot(index="especie", columns="fecha", values="error")
    _grafico(
        px.imshow(
            matriz,
            aspect="auto",
            labels={"color": "TMB"},
            title="Error absoluto por especie y mes · Piura",
        ),
        corte,
    )


def mapa(filtros, datos, corte):
    st.header("Puntos de desembarque")
    filtrado = filtrar(datos, filtros)
    observados = filtrado.groupby("puerto").toneladas.sum(min_count=1).dropna()
    geografia = cargar_puertos()
    vista = st.selectbox(
        "Vista cartogr?fica",
        ["Marcadores", "Animaci?n mensual", "Columnas 3D", "Coropleta Piura"],
        key="mapa_vista_integrante2",
    )
    if vista == "Marcadores":
        puntos = geografia.merge(observados.rename("TMB"), on="puerto")
        if len(puntos):
            fig = px.scatter(
                puntos,
                x="longitud",
                y="latitud",
                hover_name="puerto",
                hover_data=["fuente_coordenadas"],
                size="TMB",
                labels={"longitud": "Longitud (?)", "latitud": "Latitud (?)"},
                title="Volumen observado por punto de desembarque",
            )
            if LIMITE_PIURA.exists():
                for borde in cargar_limites(LIMITE_PIURA).geometry.boundary.explode(
                    index_parts=False
                ):
                    x, y = borde.xy
                    fig.add_scatter(
                        x=list(x),
                        y=list(y),
                        mode="lines",
                        line={"color": "#748d96"},
                        hoverinfo="skip",
                        showlegend=False,
                    )
            fig.update_yaxes(scaleanchor="x", scaleratio=1)
            st.plotly_chart(fig, width="stretch")
            st.download_button(
                "Descargar mapa interactivo HTML",
                fig.to_html(include_plotlyjs=True, full_html=True),
                "mapa_desembarques.html",
                "text/html",
                key="mapa_html",
            )
            st.download_button(
                "Descargar mapa PNG",
                mapa_puertos_png(puntos, LIMITE_PIURA),
                "mapa_desembarques.png",
                "image/png",
                key="mapa_png",
            )
        else:
            st.info(
                "No hay puertos con coordenadas y observaciones para estos filtros."
            )
    elif vista == "Animaci?n mensual":
        mensual = filtrado.groupby(["puerto", "fecha"], as_index=False).toneladas.sum(
            min_count=1
        )
        mensual = geografia.merge(mensual, on="puerto").dropna(subset=["toneladas"])
        if mensual.fecha.nunique() > 1:
            mensual["Mes"] = mensual.fecha.dt.strftime("%Y-%m")
            fig = px.scatter(
                mensual,
                x="longitud",
                y="latitud",
                animation_frame="Mes",
                animation_group="puerto",
                size="toneladas",
                color="puerto",
                hover_name="puerto",
                hover_data=["fuente_coordenadas"],
                range_x=[-81.5, -79.5],
                range_y=[-6.5, -3.3],
                title="Volumen mensual observado por punto (sin tiles externos)",
            )
            fig.update_yaxes(scaleanchor="x", scaleratio=1)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("La animaci?n necesita al menos dos meses con observaciones.")
    elif vista == "Columnas 3D":
        columnas = geografia.merge(observados.rename("TMB"), on="puerto")
        if not columnas.empty:
            import pydeck as pdk

            capa = pdk.Layer(
                "ColumnLayer",
                data=columnas,
                get_position="[longitud, latitud]",
                get_elevation="TMB",
                elevation_scale=1,
                radius=350,
                get_fill_color="[2, 125, 120, 190]",
                pickable=True,
                auto_highlight=True,
            )
            centro = [float(columnas.longitud.mean()), float(columnas.latitud.mean())]
            vista_inicial = pdk.ViewState(
                longitude=centro[0], latitude=centro[1], zoom=7, pitch=45, bearing=0
            )
            st.pydeck_chart(
                pdk.Deck(
                    layers=[capa],
                    initial_view_state=vista_inicial,
                    map_style=None,
                    tooltip={
                        "text": "{puerto}\nTMB: {TMB}\nFuente: {fuente_coordenadas}"
                    },
                )
            )
            st.caption("Columnas locales sin mapa base remoto; elevaci?n en TMB.")
        else:
            st.info("No hay ubicaciones verificadas con volumen para estos filtros.")
    else:
        if LIMITE_PIURA.exists() and not filtrado.empty:
            geojson = json.loads(Path(LIMITE_PIURA).read_text(encoding="utf-8"))
            total_region = float(filtrado.toneladas.sum(min_count=1))
            fig = go.Figure(
                go.Choropleth(
                    geojson=geojson,
                    locations=["PIURA"],
                    z=[total_region],
                    featureidkey="properties.NOMBDEP",
                    colorscale="Teal",
                    colorbar_title="TMB",
                    marker_line_color="#536f79",
                    hovertemplate="Piura<br>%{z:,.1f} TMB<extra></extra>",
                )
            )
            puntos = geografia.merge(observados.rename("TMB"), on="puerto")
            if len(puntos):
                fig.add_trace(
                    go.Scattergeo(
                        lon=puntos.longitud,
                        lat=puntos.latitud,
                        text=puntos.puerto,
                        customdata=puntos[["TMB", "fuente_coordenadas"]],
                        mode="markers",
                        marker={"size": 9, "color": "#102d3a"},
                        hovertemplate="%{text}<br>%{customdata[0]:,.1f} TMB<br>%{customdata[1]}<extra></extra>",
                        name="Puntos con coordenadas",
                    )
                )
            fig.update_geos(
                fitbounds="locations",
                visible=True,
                showland=True,
                landcolor="#f2f6f7",
                showcountries=False,
            )
            fig.update_layout(title="Desembarque agregado en el departamento de Piura")
            st.plotly_chart(fig, width="stretch")
            st.caption(
                "La capa disponible tiene un ?nico pol?gono departamental; no permite comparar puertos como ?reas."
            )
        else:
            st.info("No se puede crear la coropleta sin GeoJSON local y observaciones.")

    faltantes = observados.index.difference(geografia.puerto)
    if len(faltantes):
        st.caption("En la tabla tambi?n figuran puntos sin coordenadas verificadas.")
    st.dataframe(observados.rename("TMB"))
    puertos_disponibles = sorted(filtrado.puerto.dropna().unique())
    if len(puertos_disponibles) >= 2:
        with st.expander("Comparar dos puertos"):
            seleccionados = st.multiselect(
                "Puertos a comparar",
                puertos_disponibles,
                default=puertos_disponibles[:2],
                max_selections=2,
                key="mapa_comparacion_puertos",
            )
            if len(seleccionados) == 2:
                comparacion = filtrado[filtrado.puerto.isin(seleccionados)]
                comparacion = comparacion.groupby(
                    ["fecha", "puerto"], as_index=False
                ).toneladas.sum(min_count=1)
                st.plotly_chart(
                    px.line(
                        comparacion,
                        x="fecha",
                        y="toneladas",
                        color="puerto",
                        markers=True,
                        title="Serie mensual por puerto",
                    ),
                    width="stretch",
                )
    st.caption(
        f"DIREPRO Piura ? hasta {corte}. Coordenadas citadas en la capa de puntos."
    )


def escenario(filtros, datos, corte):
    st.header("Escenario 2 · Puerto y mes")
    especie = filtros.especie or st.selectbox(
        "Especie para el escenario", ESPECIES_OBJETIVO
    )
    st.caption(f"{filtros.puerto or 'Piura regional'} · {especie} · {filtros.fin}")
    st.chat_message("user").write(
        "Compara la proyección con los desembarques históricos."
    )
    if st.button("Ejecutar escenario"):
        salida = escenario_ml.invoke(
            {"especie": especie, "puerto": filtros.puerto, "mes": filtros.fin}
        )
        with st.chat_message("assistant"):
            pred = salida.get("pronostico", {})
            st.write(salida.get("mensaje", " ".join(pred.get("advertencias", []))))
            if pred.get("referencia_puerto"):
                ref = pred["referencia_puerto"]
                st.write(f"Referencia de {ref['ubicacion']}: {_tmb(ref['promedio'])}")
            if pred.get("referencia_historica"):
                st.write(
                    f"Referencia regional: {_tmb(pred['referencia_historica']['promedio'])}"
                )
            for fuente in salida.get("fragmentos", []):
                st.write(f"[{fuente['texto']}]({fuente['url']})")
            st.caption(" → ".join(salida["traza"]))
            st.download_button(
                "Descargar traza JSON",
                json.dumps(salida, ensure_ascii=False, indent=2),
                "escenario_2.json",
                "application/json",
            )
