"""Formulario de ingreso y validación de registros de desembarque."""

from __future__ import annotations

from datetime import date

import pandas as pd
import pandera.pandas as pa
import streamlit as st

from src.data.schemas import COLUMNAS, validar

MESES = (
    "Enero",
    "Febrero",
    "Marzo",
    "Abril",
    "Mayo",
    "Junio",
    "Julio",
    "Agosto",
    "Septiembre",
    "Octubre",
    "Noviembre",
    "Diciembre",
)


def validar_registro(registro: dict) -> pd.DataFrame:
    """Valida un registro usando el mismo contrato Pandera de la ingesta."""
    normalizado = {
        **registro,
        "puerto": registro["puerto"].strip(),
        "especie": registro["especie"].strip(),
        "fuente": registro["fuente"].strip(),
    }
    return validar(pd.DataFrame([normalizado], columns=COLUMNAS))


def formulario_datos(filtros=None, datos=None, corte=None) -> None:
    del filtros, datos, corte
    st.header("Ingreso tabular · RF1")
    st.caption(
        "Ingresa un registro mensual. Los volúmenes se expresan en toneladas "
        "métricas brutas (TMB); no se convierten unidades automáticamente."
    )
    hoy = date.today()
    with st.form("formulario_ingreso_tabular"):
        puerto, especie = st.columns(2)
        nombre_puerto = puerto.text_input("Puerto o punto de desembarque")
        nombre_especie = especie.text_input("Especie")
        anio_col, mes_col = st.columns(2)
        anio = anio_col.number_input(
            "Año (1990–2100)",
            min_value=1990,
            max_value=2100,
            value=min(max(hoy.year, 1990), 2100),
            step=1,
        )
        mes = mes_col.selectbox(
            "Mes",
            options=range(1, 13),
            format_func=lambda valor: MESES[valor - 1],
        )
        sin_toneladas = st.checkbox(
            "Volumen faltante / no reportado",
            help="Déjalo vacío si la fuente no informa el volumen; no equivale a cero.",
        )
        toneladas = None
        if not sin_toneladas:
            toneladas = st.number_input(
                "Desembarque (TMB)",
                min_value=0.0,
                value=0.0,
                step=0.1,
                help="Debe ser un valor no negativo. Un dato faltante no es cero.",
            )
        fuente = st.text_input("Fuente del registro")
        fecha_descarga = st.date_input("Fecha de descarga", value=hoy)
        enviado = st.form_submit_button("Validar registro", type="primary")

    if not enviado:
        registro_guardado = st.session_state.get("registro_tabular_validado")
        if registro_guardado is None:
            return
    else:
        st.session_state.pop("registro_tabular_validado", None)
        registro = {
            "puerto": nombre_puerto,
            "especie": nombre_especie,
            "anio": anio,
            "mes": mes,
            "toneladas": toneladas,
            "fuente": fuente,
            "fecha_descarga": fecha_descarga.isoformat(),
        }
        try:
            validado = validar_registro(registro)
        except pa.errors.SchemaErrors as exc:
            st.error("El registro no cumple el esquema Pandera.")
            st.dataframe(exc.failure_cases, hide_index=True)
            return
        registro_guardado = validado.iloc[0].to_dict()
        st.session_state["registro_tabular_validado"] = registro_guardado

    validado = pd.DataFrame([registro_guardado], columns=COLUMNAS)

    st.success("Registro válido según el esquema Pandera.")
    st.dataframe(validado, hide_index=True)
    st.download_button(
        "Descargar registro validado",
        validado.to_csv(index=False),
        "registro_desembarque_validado.csv",
        "text/csv",
    )
    st.info("El formulario valida y descarga el registro; no lo guarda en el dataset.")
