"""Interfaz Streamlit del grafo multimodal y su revisión humana."""

from __future__ import annotations

import base64
import uuid

import streamlit as st

from src.agents.graph import clear_agent, resume_agent, start_agent
from src.agents.report import generar_reporte_docx

ESPECIES = {
    "CONCHA_DE_ABANICO": "Concha de abanico",
    "JUREL": "Jurel",
    "MERLUZA": "Merluza",
    "NO_IDENTIFICABLE": "No identificable",
    "POTA": "Pota",
}
ESCENARIOS = {
    "Escenario 1 — visión": "escenario_1",
    "Escenario 2 — pronóstico": "escenario_2",
    "Escenario 3 — multimodal": "escenario_3",
}


def _render_result(result: dict) -> None:
    if result.get("vision"):
        st.subheader("Visión")
        st.json(result["vision"])
    if result.get("forecast"):
        st.subheader("Pronóstico")
        st.json(result["forecast"])
    if result.get("monitoring"):
        st.subheader("Monitoreo")
        st.json(result["monitoring"])
    if result.get("retrieval"):
        st.subheader("Evidencia documental")
        st.json(result["retrieval"])
    if result.get("assistant_response"):
        st.subheader("Síntesis Gemini")
        response = result["assistant_response"]
        st.markdown(response.get("respuesta", ""))
        for observation in response.get("observaciones", []):
            st.markdown(
                f"**{observation.get('tipo', 'observación')}:** "
                f"{observation.get('texto', '')}"
            )
        for citation in response.get("referencias_cientificas", []):
            st.caption(
                f"{citation.get('doc_id')} · p. {citation.get('page_number')} · "
                f"{citation.get('chunk_id')}: {citation.get('quote')}"
            )
        if response.get("preguntas_aclaracion"):
            for question in response["preguntas_aclaracion"]:
                st.info("Para continuar: " + question)
        if response.get("sin_respaldo_documental"):
            st.warning("No hay respaldo documental aprobado para la síntesis.")
        st.caption(response.get("revision", "Pendiente de revisión humana."))
    if result.get("uncertainties"):
        st.warning("Incertidumbres: " + "; ".join(result["uncertainties"]))
    if result.get("errors"):
        st.error("Errores: " + "; ".join(result["errors"]))
    with st.expander("Traza de ejecución y herramientas"):
        st.write(" → ".join(result.get("trace", [])))
        st.json(result.get("tool_invocations", []))


def _render_human_review(result: dict, thread_id: str) -> None:
    if not thread_id:
        st.error("La sesión de revisión no está disponible.")
        return
    interruptions = result.get("__interrupt__", ())
    if not interruptions:
        return
    review = interruptions[0].value
    st.warning(
        "El resultado requiere revisión de una persona especialista. "
        "El sistema no lo aprueba automáticamente."
    )
    allowed = review.get("allowed_actions", ["approve", "reject"])
    labels = {
        "approve": "Aprobar",
        "correct": "Corregir especie y recalcular",
        "reject": "Rechazar",
    }
    action = st.selectbox(
        "Decisión de revisión",
        allowed,
        format_func=lambda value: labels[value],
        key=f"agent_action_{thread_id}_{result.get('review_count', 0)}",
    )
    corrected_species = None
    if action == "correct":
        corrected_species = st.selectbox(
            "Especie corregida",
            [key for key in ESPECIES if key != "NO_IDENTIFICABLE"],
            format_func=lambda value: ESPECIES[value],
            key=f"agent_species_{thread_id}",
        )
    note = st.text_input("Nota de revisión", key=f"agent_note_{thread_id}")
    if st.button("Enviar decisión", key=f"agent_resume_{thread_id}"):
        decision = {"action": action, "note": note}
        if corrected_species:
            decision["corrected_species"] = corrected_species
        st.session_state["biomar_agent_result"] = resume_agent(thread_id, decision)
        st.rerun()


def agente(_filtros=None, _datos=None, _corte=None):
    st.header("Agente multimodal BioMar")
    st.caption(
        "Combina visión, pronóstico, monitoreo y recuperación documental. "
        "Toda salida queda pendiente de revisión humana."
    )
    labels = list(ESCENARIOS)
    selected = st.selectbox("Flujo", labels, key="biomar_agent_scenario")
    scenario = ESCENARIOS[selected]
    request: dict[str, str] = {"scenario": scenario}

    if scenario in {"escenario_1", "escenario_3"}:
        image = st.file_uploader(
            "Fotografía del ejemplar",
            type=["jpg", "jpeg", "png", "webp"],
            key=f"agent_image_{scenario}",
        )
        if image is not None:
            request["image_base64"] = base64.b64encode(image.getvalue()).decode("ascii")
            request["image_mime"] = image.type or "image/jpeg"
    if scenario == "escenario_2":
        request["species"] = st.selectbox(
            "Especie",
            list(ESPECIES),
            format_func=lambda value: ESPECIES[value],
            key="biomar_agent_forecast_species",
        )
    if scenario in {"escenario_2", "escenario_3"}:
        request["month"] = st.text_input(
            "Mes de consulta (AAAA-MM)",
            placeholder="2026-07",
            key=f"biomar_agent_month_{scenario}",
        )
        request["port"] = st.text_input(
            "Puerto (opcional)", key=f"biomar_agent_port_{scenario}"
        )
    request["question"] = st.text_input(
        "Consulta para orientar la síntesis Gemini y la búsqueda documental",
        key=f"biomar_agent_question_{scenario}",
    )

    if st.button("Ejecutar flujo", type="primary", key=f"agent_start_{scenario}"):
        thread_id = uuid.uuid4().hex
        st.session_state["biomar_agent_thread_id"] = thread_id
        st.session_state["biomar_agent_result"] = start_agent(request, thread_id)
        _guardar_resumen_agente(st.session_state["biomar_agent_result"])
        st.rerun()

    result = st.session_state.get("biomar_agent_result")
    thread_id = st.session_state.get("biomar_agent_thread_id")
    if not result:
        return
    _guardar_resumen_agente(result)
    _render_result(result)
    _render_human_review(result, thread_id)
    if result.get("status") == "approved" and result.get("report"):
        report_bytes = generar_reporte_docx(result["report"])
        st.download_button(
            "Descargar informe revisado (.docx)",
            data=report_bytes,
            file_name="informe_biomar.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        if st.button("Cerrar caso", key=f"agent_close_{thread_id}"):
            clear_agent(thread_id)
            st.session_state.pop("biomar_agent_result", None)
            st.session_state.pop("biomar_agent_thread_id", None)
            st.session_state.pop("biomar_agent_summary", None)
            st.rerun()
    elif result.get("status") == "rejected":
        st.error("Caso rechazado por revisión humana; no se generó informe.")
        if st.button("Cerrar caso", key=f"agent_close_{thread_id}"):
            clear_agent(thread_id)
            st.session_state.pop("biomar_agent_result", None)
            st.session_state.pop("biomar_agent_thread_id", None)
            st.session_state.pop("biomar_agent_summary", None)
            st.rerun()
    elif result.get("status") in {
        "invalid_request",
        "invalid_decision",
        "report_blocked",
    } and st.button("Cerrar caso", key=f"agent_close_{thread_id}"):
        clear_agent(thread_id)
        st.session_state.pop("biomar_agent_result", None)
        st.session_state.pop("biomar_agent_thread_id", None)
        st.session_state.pop("biomar_agent_summary", None)
        st.rerun()


def _guardar_resumen_agente(result):
    st.session_state["biomar_agent_summary"] = {
        key: result.get(key)
        for key in (
            "status",
            "species",
            "vision",
            "forecast",
            "monitoring",
            "assistant_response",
            "uncertainties",
            "errors",
        )
        if result.get(key) is not None
    }
