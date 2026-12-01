"""Document assistant and ethics panels."""

from __future__ import annotations

import json
import uuid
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
    from src.rag.memory import SessionMemory
    from src.rag.retriever import HybridRetriever
    from src.rag.safety import (
        consulta_en_dominio,
        detectar_inyeccion,
        requiere_autoridad_humana,
    )

    st.header("Asistente documental")
    st.caption("Respuestas basadas en el corpus cientifico disponible.")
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
    st.session_state.setdefault("biomar_rag_memory", SessionMemory())
    st.session_state.setdefault("biomar_rag_session_id", uuid.uuid4().hex)
    memory = st.session_state["biomar_rag_memory"]
    session_id = st.session_state["biomar_rag_session_id"]
    for turn in memory.get(session_id):
        with st.chat_message("user"):
            st.write(turn["question"])
        with st.chat_message("assistant"):
            st.write(turn["answer"])
    question = st.chat_input("Pregunta sobre especies o documentos del corpus")
    if not question:
        return
    if detectar_inyeccion(question):
        st.warning("Se rechazó la instrucción por intentar alterar las reglas del asistente.")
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
    history = memory.get(session_id)
    retriever = HybridRetriever(chunks)
    result = retriever.search(question, filters=filtros_documentales)
    if result["sin_respaldo"]:
        st.info("No se encontro evidencia documental suficiente para responder.")
        memory.add(session_id, question, "Sin respaldo documental")
        return
    if st.session_state.get("modo_demo_offline", False):
        st.info(
            "Demo offline: se muestran pasajes locales sin generar una respuesta "
            "ni contactar un proveedor LLM."
        )
        for doc in result["results"]:
            with st.expander(
                f"{doc.get('document_title')} - p. {doc.get('page_number')} - {doc.get('doc_id')}"
            ):
                st.write(doc.get("content", ""))
                st.caption(doc.get("source", ""))
        memory.add(session_id, question, "Pasajes locales; respuesta no generada.")
        return
    try:
        from src.llm.client import create_chat_model
        from src.rag.chain import answer_question

        answer = answer_question(
            question,
            retriever,
            create_chat_model(),
            filters=filtros_documentales,
            history=history,
        )
        st.write(answer.answer)
        if answer.uncertainty:
            st.caption(f"Incertidumbre: {answer.uncertainty}")
        for citation in answer.citations:
            with st.expander(f"{citation.doc_id} - pagina {citation.page_number}"):
                st.write(citation.quote)
                st.caption(citation.source)
        if answer.sin_respaldo:
            st.info("El verificador marco la respuesta sin respaldo.")
        memory.add(session_id, question, answer.answer)
    except (RuntimeError, ValueError, ImportError, OSError, TimeoutError) as exc:
        st.warning(
            "El proveedor LLM no está disponible; se muestran pasajes sin generar respuesta."
        )
        st.caption(f"Estado del proveedor: {type(exc).__name__}")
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
