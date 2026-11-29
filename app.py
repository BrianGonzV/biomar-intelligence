"""Aplicación de BioMar Intelligence para el piloto de datos y ML."""

import streamlit as st

from src.ui.dashboard_ml import (
    desembarques,
    escenario,
    laboratorio,
    mapa,
    panel_filtros,
    pronostico,
)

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
}
seleccion = st.sidebar.radio("Panel", list(vistas), key="panel")
vistas[seleccion](filtros, datos, corte)
