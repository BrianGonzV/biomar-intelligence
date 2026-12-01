"""Aplicación de BioMar Intelligence para el piloto de datos y ML."""

import os
import time

import streamlit as st

from src.ui.agent import agente
from src.ui.dashboard_ml import (
    desembarques,
    escenario,
    laboratorio,
    mapa,
    panel_filtros,
    pronostico,
)
from src.ui.dashboard_vision import laboratorio_vision, vision
from src.ui.rag import asistente, limites_etica
from src.ui.session import sesion_expirada
from src.ui.tabular_form import formulario_datos

st.set_page_config(page_title="BioMar Intelligence", layout="wide")

KIOSCO_LIMITE_SEGUNDOS = int(os.getenv("BIOMAR_KIOSCO_TIMEOUT_SECONDS", "180"))
if KIOSCO_LIMITE_SEGUNDOS <= 0:
    raise ValueError("BIOMAR_KIOSCO_TIMEOUT_SECONDS debe ser mayor que cero.")


def _reiniciar_sesion():
    modo_kiosco = st.session_state.get("modo_kiosco", False)
    demo_offline = st.session_state.get("modo_demo_offline", False)
    st.session_state.clear()
    st.session_state["modo_kiosco"] = modo_kiosco
    st.session_state["modo_demo_offline"] = demo_offline
    st.session_state["biomar_sesion_reiniciada"] = True
    st.session_state["biomar_ultima_actividad"] = time.monotonic()


@st.fragment(run_every="5s")
def _vigilar_inactividad():
    if not st.session_state.get("modo_kiosco", False):
        return
    ultima = st.session_state.get("biomar_ultima_actividad", time.monotonic())
    if sesion_expirada(ultima, time.monotonic(), KIOSCO_LIMITE_SEGUNDOS):
        _reiniciar_sesion()
        st.rerun()


st.session_state["biomar_ultima_actividad"] = time.monotonic()
st.sidebar.title("BioMar Intelligence")
st.sidebar.toggle(
    "Modo demo offline",
    key="modo_demo_offline",
    help="Usa solo el corpus y las funciones locales; no invoca proveedores LLM.",
)
st.sidebar.toggle(
    "Modo kiosco",
    key="modo_kiosco",
    help=(
        "Borra filtros, conversación y resultados tras "
        f"{KIOSCO_LIMITE_SEGUNDOS} segundos sin interacción."
    ),
)
if st.session_state.get("modo_kiosco", False):
    _vigilar_inactividad()
    st.sidebar.caption(
        f"La sesión se reinicia tras {KIOSCO_LIMITE_SEGUNDOS} segundos de inactividad."
    )
if st.sidebar.button("Reiniciar sesión"):
    _reiniciar_sesion()
    st.rerun()
if st.session_state.pop("biomar_sesion_reiniciada", False):
    st.sidebar.success("Sesión reiniciada; no se guardan datos personales.")
st.title("BioMar Intelligence")
filtros, datos, corte = panel_filtros()
vistas = {
    "Ingreso tabular (RF1)": formulario_datos,
    "Desembarques": desembarques,
    "Pronóstico": pronostico,
    "Laboratorio ML": laboratorio,
    "Mapa": mapa,
    "Escenario 2": escenario,
    "Agente integrado": agente,
    "Visión": vision,
    "Laboratorio CV": laboratorio_vision,
    "Agente multimodal": agente,
    "Asistente": asistente,
    "Límites y ética": limites_etica,
}
seleccion = st.sidebar.radio("Panel", list(vistas), key="panel")
if datos is None and seleccion not in {
    "Ingreso tabular (RF1)",
    "Agente integrado",
    "Visión",
    "Laboratorio CV",
    "Asistente",
    "Límites y ética",
}:
    st.warning(
        "Esta vista necesita el agregado local de desembarques. "
        "Ejecuta `uv run python -m src.data.monitoreo` cuando el dato DVC esté disponible."
    )
    st.stop()
vistas[seleccion](filtros, datos, corte)
