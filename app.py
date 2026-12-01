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
    st.session_state.clear()
    st.session_state["modo_kiosco"] = modo_kiosco
    st.session_state["biomar_sesion_reiniciada"] = True
    st.session_state["biomar_ultima_actividad"] = time.monotonic()


def _chatbot_flotante(filtros, datos, corte):
    st.markdown(
        """
        <style>
        div.st-key-biomar-chat-launcher {
            position: fixed !important;
            right: 1.25rem;
            bottom: 1.25rem;
            z-index: 9999;
            width: fit-content;
        }
        div.st-key-biomar-chat-launcher button {
            width: 3.75rem;
            height: 3.75rem;
            min-width: 3.75rem;
            min-height: 3.75rem;
            padding: 0;
            border-radius: 50%;
            box-shadow: 0 0.25rem 0.8rem rgba(0, 0, 0, 0.25);
        }
        div.st-key-biomar-chat-launcher button p {
            margin: 0;
            font-size: 1.6rem;
            line-height: 1;
        }
        div[data-testid="stPopoverBody"][aria-label="🤖"] {
            position: fixed !important;
            top: auto !important;
            right: 1.25rem !important;
            bottom: 5.5rem !important;
            left: auto !important;
            width: min(28rem, calc(100vw - 2rem)) !important;
            max-width: calc(100vw - 2rem) !important;
            max-height: min(75vh, 42rem) !important;
            margin: 0 !important;
            overflow-y: auto !important;
            transform: none !important;
        }
        @media (max-width: 640px) {
            div.st-key-biomar-chat-launcher {
                right: 0.75rem;
                bottom: 0.75rem;
            }
            div[data-testid="stPopoverBody"][aria-label="🤖"] {
                right: 0.75rem !important;
                bottom: 5rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.popover(
        "🤖",
        key="biomar-chat-launcher",
        type="primary",
        help="Abrir el chatbot BioMar",
        on_change="rerun",
    ) as chatbot:
        if chatbot.open:
            asistente(filtros, datos, corte)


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
    "Modo kiosco",
    key="modo_kiosco",
    help=(
        "Borra filtros y resultados tras "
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
    "Límites y ética": limites_etica,
}
seleccion = st.sidebar.radio("Panel", list(vistas), key="panel")
if datos is None and seleccion not in {
    "Ingreso tabular (RF1)",
    "Visión",
    "Laboratorio CV",
    "Agente multimodal",
    "Límites y ética",
}:
    st.warning(
        "Esta vista necesita el agregado local de desembarques. "
        "Verifica `data/processed/desembarques.parquet` y ejecuta "
        "`uv run python -m src.data.monitoreo` para generarlo."
    )
else:
    vistas[seleccion](filtros, datos, corte)
_chatbot_flotante(filtros, datos, corte)
