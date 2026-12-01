"""Componentes Streamlit que comparten filtros de desembarque y pronóstico."""

import json

import pandas as pd
import plotly.express as px
import streamlit as st
from st_aggrid import AgGrid

from src.core.escenario_ml import escenario_ml
from src.data.monitoreo import AGREGADOS, Filtros, filtrar, generar_reporte_monitoreo
from src.geo.loaders import LIMITE_PIURA, cargar_limites, cargar_puertos
from src.ml.features import ESPECIES_OBJETIVO
from src.ml.pronostico import (
    RAIZ,
    RUTA_MODELO,
    explicar_pronostico,
    leer_archivo,
    pronosticar_desembarque,
)
from src.ui import charts
from src.ui.maps import (
    figura_comparacion,
    figura_puertos,
    figura_puertos_mensual,
    html_mapa_offline,
    mapa_columnas_3d,
    resumen_cobertura,
    tabla_puertos,
    volumen_por_puerto,
)


@st.cache_data(show_spinner=False)
def cargar_agregados(modificacion):
    return pd.read_parquet(AGREGADOS)


@st.cache_data(show_spinner=False)
def cargar_resultados(modificacion):
    return json.loads((RAIZ / "eval/ml/resultados.json").read_text(encoding="utf-8"))


def panel_filtros():
    if not AGREGADOS.exists():
        st.sidebar.warning(
            "Los paneles de desembarques requieren el agregado local. "
            "Generalo con `uv run python -m src.data.monitoreo`."
        )
        return None, None, None
    datos = cargar_agregados(AGREGADOS.stat().st_mtime_ns)
    fechas = sorted(datos.fecha.dt.strftime("%Y-%m").unique())
    puerto = st.sidebar.selectbox(
        "Puerto",
        [None, *sorted(datos.puerto.unique())],
        format_func=lambda p: p or "Todos los puertos",
        key="filtro_puerto",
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
    st.session_state["biomar_last_forecast"] = {
        "filtros": {
            "especie": especie,
            "mes": filtros.fin,
            "puerto": filtros.puerto,
        },
        "resultado": resultado.model_dump(mode="json"),
    }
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
    geografia = cargar_puertos()
    limite = cargar_limites(LIMITE_PIURA) if LIMITE_PIURA.exists() else None
    volumen = volumen_por_puerto(datos, filtros)
    tabla = tabla_puertos(volumen, geografia)
    cobertura = resumen_cobertura(tabla)
    vista = st.selectbox(
        "Vista cartográfica",
        ["Marcadores", "Animación mensual", "Columnas 3D", "Resumen regional"],
        key="mapa_vista_integrante2",
    )
    if cobertura.toneladas_total is not None:
        columnas = st.columns(3)
        columnas[0].metric("Volumen filtrado", _tmb(cobertura.toneladas_total))
        columnas[1].metric(
            "Volumen ubicado",
            "Sin dato"
            if cobertura.porcentaje_ubicado is None
            else f"{cobertura.porcentaje_ubicado:.1f} %",
        )
        columnas[2].metric(
            "Puertos sin coordenadas", len(cobertura.puertos_sin_ubicacion)
        )
    if cobertura.puertos_sin_ubicacion:
        st.caption(
            "Sin ubicación: " + ", ".join(cobertura.puertos_sin_ubicacion)
        )
    if vista == "Marcadores":
        figura = figura_puertos(
            geografia,
            volumen,
            limite=limite,
            seleccionado=filtros.puerto,
            fuente="DIREPRO Piura · datos agregados observados",
        )
        st.plotly_chart(
            figura,
            width="stretch",
            on_select=_sincronizar_puerto_mapa,
            selection_mode="points",
            key="mapa_puntos",
        )
        st.caption("Selecciona un puerto para filtrar los demás paneles.")
        st.download_button(
            "Descargar mapa interactivo offline",
            html_mapa_offline(figura),
            "mapa_desembarques.html",
            "text/html",
            key="mapa_html",
        )
    elif vista == "Columnas 3D":
        deck, _, sin_ubicacion = mapa_columnas_3d(
            geografia, volumen, limite=limite
        )
        st.pydeck_chart(deck, width="stretch")
        st.caption(
            "Columnas locales sin mapa base remoto; la altura representa TMB."
        )
        if not sin_ubicacion.empty:
            st.dataframe(
                sin_ubicacion[["puerto", "toneladas"]],
                hide_index=True,
                use_container_width=True,
            )
    elif vista == "Animación mensual":
        figura = figura_puertos_mensual(
            datos,
            filtros,
            geografia,
            limite=limite,
            fuente="DIREPRO Piura · datos agregados observados",
        )
        st.plotly_chart(figura, width="stretch")
        st.download_button(
            "Descargar animación HTML offline",
            html_mapa_offline(figura),
            "mapa_desembarques_animado.html",
            "text/html",
            key="mapa_animacion_html",
        )
    else:
        figura = figura_puertos(
            geografia,
            volumen,
            limite=limite,
            seleccionado=filtros.puerto,
            fuente="DIREPRO Piura · agregado regional",
            titulo=f"Resumen regional · {filtros.inicio} a {filtros.fin}",
            enfocar_puertos=True,
        )
        st.plotly_chart(figura, width="stretch")
        st.info(
            "El límite local representa todo Piura; no se presenta como coropleta "
            "por puerto porque no hay polígonos oficiales de cada puerto."
        )
    filtrado = filtrar(datos, filtros.model_copy(update={"puerto": None}))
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
                st.plotly_chart(
                    figura_comparacion(
                        datos,
                        filtros,
                        seleccionados[0],
                        seleccionados[1],
                        fuente=f"DIREPRO Piura · hasta {corte}",
                    ),
                    width="stretch",
                )
    st.caption(
        f"DIREPRO Piura · hasta {corte}. Coordenadas citadas en la capa de puntos."
    )


def _sincronizar_puerto_mapa():
    evento = st.session_state.get("mapa_puntos")
    if evento is None:
        return
    puerto = _puerto_seleccionado(evento)
    if puerto:
        st.session_state["filtro_puerto"] = puerto


def _puerto_seleccionado(evento):
    for punto in evento.selection.points:
        puerto = punto.get("text")
        if not puerto:
            datos = punto.get("customdata", [])
            puerto = datos[-1] if len(datos) > 4 else None
        if puerto:
            return puerto
    return None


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
