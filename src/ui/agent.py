<<<<<<< HEAD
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
    if result.get("answer"):
        st.subheader("Respuesta")
        st.write(result["answer"].get("answer", ""))
        if result["answer"].get("uncertainty"):
            st.warning(result["answer"]["uncertainty"])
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
        "Pregunta para el corpus (opcional)",
        key=f"biomar_agent_question_{scenario}",
    )

    if st.button("Ejecutar flujo", type="primary", key=f"agent_start_{scenario}"):
        thread_id = uuid.uuid4().hex
        st.session_state["biomar_agent_thread_id"] = thread_id
        st.session_state["biomar_agent_result"] = start_agent(request, thread_id)
        st.rerun()

    result = st.session_state.get("biomar_agent_result")
    thread_id = st.session_state.get("biomar_agent_thread_id")
    if not result:
        return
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
            st.rerun()
    elif result.get("status") == "rejected":
        st.error("Caso rechazado por revisión humana; no se generó informe.")
        if st.button("Cerrar caso", key=f"agent_close_{thread_id}"):
            clear_agent(thread_id)
            st.session_state.pop("biomar_agent_result", None)
            st.session_state.pop("biomar_agent_thread_id", None)
            st.rerun()
    elif result.get("status") in {
        "invalid_request",
        "invalid_decision",
        "report_blocked",
    } and st.button("Cerrar caso", key=f"agent_close_{thread_id}"):
        clear_agent(thread_id)
        st.session_state.pop("biomar_agent_result", None)
        st.session_state.pop("biomar_agent_thread_id", None)
        st.rerun()
=======
"""Interfaz para ejecutar y aprobar el flujo integrado del agente."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import streamlit as st
import yaml
from langgraph.types import Command

from src.agents.graph import crear_agente_local
from src.agents.tools import cargar_retriever

RAIZ = Path(__file__).resolve().parents[2]


@st.cache_resource
def _agente():
    return crear_agente_local(cargar_retriever())


def _guardar_resultado(resultado, thread_id):
    interrupciones = resultado.get("__interrupt__", [])
    if interrupciones:
        st.session_state["biomar_agente_pendiente"] = {
            "thread_id": thread_id,
            "revision": interrupciones[0].value,
        }
    else:
        st.session_state.pop("biomar_agente_pendiente", None)
        st.session_state["biomar_agente_resultado"] = resultado


def _mostrar_resultado(resultado):
    if resultado.get("estado") == "rechazado_por_revisor":
        st.warning("El informe fue rechazado y no se generó.")
        return
    informe = resultado.get("informe")
    if informe:
        st.success("Informe aprobado por la persona revisora.")
        st.json(informe)
        st.download_button(
            "Descargar traza e informe JSON",
            json.dumps(informe, ensure_ascii=False, indent=2),
            file_name="biomar_informe_agente.json",
            mime="application/json",
            key="biomar_agente_descargar",
        )
    elif resultado.get("estado") != "aprobado":
        st.error(f"El flujo terminó con estado: {resultado.get('estado', 'desconocido')}")


def agente(filtros=None, _datos=None, _corte=None):
    st.header("Agente integrado")
    st.caption(
        "Orquesta visión, pronóstico, monitoreo y búsqueda documental. "
        "El informe requiere aprobación humana."
    )
    try:
        grafo = _agente()
    except (FileNotFoundError, ValueError) as exc:
        st.error("No se pudo inicializar el agente con el corpus local.")
        st.caption(str(exc))
        return

    catalogo = yaml.safe_load(
        (RAIZ / "configs/vision_clases.yaml").read_text(encoding="utf-8")
    )
    especies = [str(clase["id"]) for clase in catalogo["clases"]]
    opciones = [None, *especies]
    defecto_especie = getattr(filtros, "especie", None)
    defecto_puerto = getattr(filtros, "puerto", None)
    defecto_mes = getattr(filtros, "fin", None)

    with st.form("biomar_agente_form"):
        foto = st.file_uploader(
            "Fotografía opcional",
            type=["jpg", "jpeg", "png", "webp"],
            max_upload_size=20,
            key="biomar_agente_foto",
        )
        especie = st.selectbox(
            "Especie manual (opcional)",
            opciones,
            index=opciones.index(defecto_especie) if defecto_especie in especies else 0,
            format_func=lambda valor: valor or "No especificada",
        )
        puerto = st.text_input("Puerto (opcional)", value=defecto_puerto or "")
        mes = st.text_input("Mes (AAAA-MM)", value=defecto_mes or "")
        iniciar = st.form_submit_button("Ejecutar flujo")

    if iniciar:
        thread_id = uuid.uuid4().hex
        try:
            resultado = grafo.invoke(
                {
                    "imagen": foto.getvalue() if foto else None,
                    "especie_solicitada": especie,
                    "puerto": puerto.strip() or None,
                    "mes": mes.strip(),
                    "incertidumbres": [],
                    "errores": [],
                    "llamadas_herramientas": [],
                    "traza": [],
                    "rondas_revision": 0,
                },
                {"configurable": {"thread_id": thread_id}},
            )
        except ValueError as exc:
            st.error("La solicitud no tiene un formato aceptado.")
            st.caption(str(exc))
            return
        _guardar_resultado(resultado, thread_id)

    pendiente = st.session_state.get("biomar_agente_pendiente")
    if pendiente:
        revision = pendiente["revision"]
        st.subheader("Revisión humana requerida")
        st.write(f"Especie: {revision.get('especie') or 'Sin identificar'}")
        st.write(
            "Incertidumbres: "
            + (
                "; ".join(revision.get("incertidumbres", []))
                or "No se reportaron incertidumbres adicionales."
            )
        )
        with st.expander("Pronóstico y evidencia para revisar"):
            st.json(
                {
                    "pronostico": revision.get("pronostico"),
                    "recuperacion": revision.get("recuperacion"),
                }
            )
        accion = st.selectbox(
            "Decisión",
            revision["opciones"],
            format_func=lambda valor: {
                "aprobar": "Aprobar informe",
                "corregir_especie": "Corregir especie y recalcular",
                "rechazar": "Rechazar informe",
            }[valor],
            key="biomar_agente_decision",
        )
        correccion = None
        if accion == "corregir_especie":
            correccion = st.selectbox(
                "Especie corregida", especies, key="biomar_agente_correccion"
            )
        if st.button("Confirmar decisión", key="biomar_agente_confirmar"):
            try:
                resultado = grafo.invoke(
                    Command(
                        resume={
                            "accion": accion,
                            "especie": correccion,
                        }
                    ),
                    {"configurable": {"thread_id": pendiente["thread_id"]}},
                )
            except ValueError as exc:
                st.error("No se pudo aplicar la decisión humana.")
                st.caption(str(exc))
                return
            _guardar_resultado(resultado, pendiente["thread_id"])
            st.rerun()

    resultado = st.session_state.get("biomar_agente_resultado")
    if resultado:
        st.subheader("Resultado del flujo")
        _mostrar_resultado(resultado)
>>>>>>> c0ace0b (etapa 4)
