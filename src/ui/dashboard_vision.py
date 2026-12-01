"""Panel de visión; funciona sin pesos mostrando el estado real del artefacto."""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from PIL import Image, UnidentifiedImageError

from src.vision.inference import MAX_BYTES, identificar_especie


def vision(filtros, datos, corte):
    st.header("Identificación visual experimental")
    st.caption(
        "Sube una fotografía autorizada. La salida requiere revisión humana y no confirma la identidad del ejemplar."
    )
    archivo = st.file_uploader(
        "Fotografía del ejemplar",
        type=["jpg", "jpeg", "png", "webp"],
        max_upload_size=20,
        key="vision_upload",
    )
    if archivo is None:
        st.info("No se ha seleccionado una imagen.")
        return
    if archivo.size > MAX_BYTES:
        st.error("La imagen supera el límite de 20 MB.")
        return
    contenido = archivo.getvalue()
    resultado = identificar_especie(contenido, mime_type=archivo.type, gradcam=True)
    try:
        imagen = Image.open(io.BytesIO(contenido)).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        st.error("No se pudo leer la imagen. Comprueba el archivo y su formato.")
        return
    st.session_state["biomar_last_vision"] = {
        "estado": resultado.estado,
        "especie": resultado.especie,
        "confianza_calibrada": resultado.confianza_calibrada,
        "advertencias": resultado.advertencias,
        "top_k": [item.model_dump(mode="json") for item in resultado.top_k],
    }
    st.image(imagen, caption=archivo.name, width="stretch")
    if resultado.estado == "modelo_no_cargado":
        st.warning(
            "El artefacto de visión no está cargado. La imagen fue validada, pero no se generó una predicción."
        )
        for aviso in resultado.advertencias:
            st.caption(aviso)
        return
    if resultado.estado == "noevaluable":
        st.warning("Imagen no evaluable con la entrada recibida.")
    elif resultado.estado == "no_identificable":
        st.warning(
            "No se identifica una especie con suficiente confianza; revisa la imagen con una persona experta."
        )
    elif resultado.estado == "fuerade_catalogo":
        st.warning(
            "La entrada fue rechazada por el umbral configurado; no se confirma una especie."
        )
    elif resultado.estado == "error_inferencia":
        st.error("Ocurrió un error técnico; no se generó una identificación válida.")
    elif resultado.estado == "ok":
        st.success(
            "El modelo propone una especie. Confirma la identificación con una persona experta."
        )
        st.metric("Especie propuesta", resultado.especie or "Sin predicción")
        if resultado.confianza_calibrada is not None:
            st.metric(
                "Confianza calibrada del modelo", f"{resultado.confianza_calibrada:.1%}"
            )
    for aviso in resultado.advertencias:
        st.caption(aviso)
    if resultado.top_k:
        st.subheader("Alternativas del modelo")
        st.dataframe([x.model_dump() for x in resultado.top_k], hide_index=True)
    if resultado.gradcam:
        opacidad = st.slider("Opacidad de Grad-CAM", 0.0, 1.0, 0.45, 0.05)
        mapa = np.asarray(resultado.gradcam["heatmap"], dtype=float)
        base = np.asarray(imagen.resize((mapa.shape[1], mapa.shape[0])))
        figura = go.Figure()
        figura.add_trace(go.Image(z=base))
        figura.add_trace(
            go.Heatmap(
                z=mapa,
                colorscale="Jet",
                opacity=opacidad,
                showscale=False,
                hoverinfo="skip",
            )
        )
        figura.update_layout(
            title="Grad-CAM: atribución aproximada del modelo",
            xaxis={"visible": False},
            yaxis={"visible": False},
            margin={"l": 0, "r": 0, "t": 40, "b": 0},
        )
        st.plotly_chart(figura, width="stretch")
        st.caption("Grad-CAM no es evidencia taxonómica ni explicación causal.")
    st.download_button(
        "Descargar resultado JSON",
        resultado.model_dump_json(indent=2),
        "identificacion_vision.json",
        "application/json",
        key="vision_resultado_json",
    )


def laboratorio_vision(filtros=None, datos=None, corte=None):
    """Laboratorio CV que consume el resultado JSON del test, nunca muestras inventadas."""
    st.header("Laboratorio CV")
    ruta = Path("eval/vision/resultados.json")
    if not ruta.is_file():
        st.info(
            "No hay resultados visuales. Genera un test independiente con `uv run python -m src.vision.evaluation` cuando existan datos, split y checkpoint."
        )
        return
    import json

    informe = json.loads(ruta.read_text(encoding="utf-8"))
    metricas = informe["metrics"]
    columnas = st.columns(4)
    columnas[0].metric("Test n", informe.get("n_test", metricas.get("n", "—")))
    columnas[1].metric("Accuracy", f"{metricas['accuracy']:.3f}")
    columnas[2].metric("Macro-F1", f"{metricas['macro_f1']:.3f}")
    ece = metricas.get("ece_10_bins")
    columnas[3].metric("ECE", "No disponible" if ece is None else f"{ece:.3f}")
    clases = metricas["clases"]
    figura = go.Figure(
        go.Heatmap(
            z=metricas["matriz_confusion"],
            x=clases,
            y=clases,
            colorscale="Blues",
            texttemplate="%{z}",
            hovertemplate="Real: %{y}<br>Predicho: %{x}<br>n=%{z}<extra></extra>",
        )
    )
    figura.update_layout(
        title="Matriz de confusión · test",
        xaxis_title="Predicción",
        yaxis_title="Etiqueta de referencia",
    )
    st.plotly_chart(figura, width="stretch")
    reporte = metricas["classification_report"]
    filas = [
        {"Especie": clase, **reporte[clase]} for clase in clases if clase in reporte
    ]
    st.dataframe(pd.DataFrame(filas), hide_index=True)
    fiabilidad = metricas.get("fiabilidad_10_bins", [])
    if fiabilidad:
        f = pd.DataFrame(fiabilidad)
        grafico = go.Figure()
        grafico.add_scatter(
            x=[0, 1], y=[0, 1], mode="lines", name="Perfecta calibración"
        )
        grafico.add_scatter(
            x=f.confianza_media,
            y=f.accuracy,
            mode="markers+lines",
            marker={"size": f.n},
            name="Test",
        )
        grafico.update_layout(
            title="Diagrama de fiabilidad",
            xaxis_title="Confianza media",
            yaxis_title="Acierto observado",
            xaxis_range=[0, 1],
            yaxis_range=[0, 1],
        )
        st.plotly_chart(grafico, width="stretch")
    riesgo = metricas.get("cobertura_riesgo", [])
    if riesgo:
        f = pd.DataFrame(riesgo).dropna(subset=["riesgo_error"])
        st.plotly_chart(
            go.Figure(
                go.Scatter(
                    x=f.cobertura,
                    y=f.riesgo_error,
                    mode="lines+markers",
                    text=f.umbral,
                    hovertemplate="Cobertura %{x:.2f}<br>Riesgo %{y:.2f}<br>Umbral %{text:.2f}<extra></extra>",
                )
            ).update_layout(
                title="Cobertura-riesgo",
                xaxis_title="Cobertura aceptada",
                yaxis_title="Error entre aceptadas",
            ),
            width="stretch",
        )
    por_especie = metricas.get("recall_por_especie", [])
    if por_especie:
        st.dataframe(
            pd.DataFrame({"Especie": clases, "Recall": por_especie}), hide_index=True
        )
    st.caption(
        f"Modelo: {informe.get('model_id', 'sin identificador')} · SHA-256 checkpoint: {informe.get('checkpoint_sha256', 'no registrado')}"
    )
