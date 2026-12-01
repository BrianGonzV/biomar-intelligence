"""Document assistant and ethics panels."""

from __future__ import annotations

import json
import os
from pathlib import Path

import streamlit as st


def _chunks():
    path = Path("data/corpus_chunks/chunks_500.jsonl")
    if not path.is_file():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _filtros_chat(filtros):
    especie = getattr(filtros, "especie", None)
    return {"species": especie} if especie else None


def asistente(_filtros=None, _datos=None, _corte=None):
    from src.rag.local import crear_retriever_local
    from src.rag.safety import (
        consulta_en_dominio,
        detectar_inyeccion,
        requiere_autoridad_humana,
    )

    st.header("Buscador documental (RAG)")
    st.caption(
        "Recupera fragmentos del corpus local. No redacta respuestas; "
        "verifica siempre la fuente y la página."
    )
    filtros_documentales = _filtros_chat(_filtros)
    contexto = []
    if getattr(_filtros, "puerto", None):
        contexto.append(f"Puerto seleccionado: {_filtros.puerto}")
    if getattr(_filtros, "especie", None):
        contexto.append(f"Especie: {_filtros.especie}")
    if contexto:
        st.info("Contexto del mapa: " + " · ".join(contexto))
        if getattr(_filtros, "puerto", None):
            st.caption(
                "El corpus no contiene filtros geográficos; el puerto es contexto "
                "y la recuperación se filtra por especie."
            )
    with st.form("biomar_rag_search"):
        question = st.text_input("Consulta sobre especies o documentos del corpus")
        submitted = st.form_submit_button("Buscar pasajes")
    if not submitted:
        return
    question = question.strip()
    if not question:
        st.warning("Escribe una consulta antes de buscar.")
        return
    if detectar_inyeccion(question):
        st.warning("La consulta fue bloqueada por el control de instrucciones.")
        return
    if not consulta_en_dominio(question):
        st.info(
            "Esta pregunta esta fuera del dominio pesquero/documental del prototipo."
        )
        return
    if requiere_autoridad_humana(question):
        st.warning(
            "La consulta requiere autoridad competente; el asistente no emite sanciones ni determina legalidad."
        )
        return
    chunks = _chunks()
    if not chunks:
        st.warning("El corpus no esta indexado; consulta el manual RAG.")
        return
    dense_enabled = os.getenv("BIOMAR_RAG_DENSE", "").strip().lower() in {
        "1",
        "true",
        "yes",
    }
    retriever, retrieval_warning, _dense_only = crear_retriever_local(
        chunks, dense=dense_enabled
    )
    if retrieval_warning:
        st.warning(retrieval_warning)
    result = retriever.search(question, filters=filtros_documentales)
    if result.get("dense_warning"):
        st.warning(result["dense_warning"])
    if result["sin_respaldo"]:
        if result.get("reason") == "umbral_no_calibrado":
            st.info(
                "El umbral de relevancia no está calibrado y aprobado; "
                "estos pasajes no se presentan como evidencia suficiente."
            )
        else:
            st.info("No se encontró evidencia documental suficiente.")
        candidates = result.get("candidates", [])
        if candidates:
            st.warning("Pasajes candidatos para revisión; no son respaldo aprobado.")
            for doc in candidates:
                with st.expander(
                    f"{doc.get('document_title')} - p. {doc.get('page_number')} - {doc.get('doc_id')}"
                ):
                    st.write(doc.get("content", ""))
                    st.caption(doc.get("source", ""))
        return
    st.info(
        f"Se recuperaron {len(result['results'])} pasajes. "
        "La aplicación no genera una respuesta; revisa estas fuentes."
    )
    for doc in result["results"]:
        with st.expander(
            f"{doc.get('document_title')} - p. {doc.get('page_number')} - {doc.get('doc_id')}"
        ):
            st.write(doc.get("content", ""))
            st.caption(doc.get("source", ""))


def limites_etica(_filtros=None, _datos=None, _corte=None):
    st.header("Limites y etica")
    st.markdown("""
    - Este prototipo recupera documentacion cientifica; no sustituye especialistas.
    - El corpus es pequeno y no representa toda la diversidad pesquera del Peru.
    - Verifique las citas en el PDF original.
    - El modulo no emite sanciones, decisiones administrativas ni asesoramiento legal.
    - Pronosticos, clasificaciones visuales y evidencia documental son salidas distintas.
    - Los documentos pueden contener errores o instrucciones maliciosas; las defensas son de mejor esfuerzo.
    - Entrevistas, evaluacion experta y comparacion de modelos siguen pendientes.
    """)
