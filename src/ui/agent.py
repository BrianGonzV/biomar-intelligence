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
