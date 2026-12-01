"""Aplicación de BioMar Intelligence para el piloto de datos y ML."""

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

st.set_page_config(page_title="BioMar Intelligence", layout="wide")
st.sidebar.title("BioMar Intelligence")
st.title("BioMar Intelligence")
filtros, datos, corte = panel_filtros()
vistas = {
    "Desembarques": desembarques,
    "Pronóstico": pronostico,
    "Laboratorio ML": laboratorio,
    "Mapa": mapa,
    "Escenario 2": escenario,
    "Visión": vision,
    "Laboratorio CV": laboratorio_vision,
    "Agente multimodal": agente,
    "Asistente": asistente,
    "Límites y ética": limites_etica,
}
seleccion = st.sidebar.radio("Panel", list(vistas), key="panel")
vistas[seleccion](filtros, datos, corte)
