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


def _contexto_calculado(filtros, datos, corte):
    desembarque_observado = None
    if filtros is not None and datos is not None:
        from src.data.monitoreo import generar_reporte_monitoreo

        desembarque_observado = generar_reporte_monitoreo(
            filtros.model_copy(update={"inicio": filtros.fin}),
            datos=datos,
        ).model_dump(mode="json")
    return {
        "filtros_seleccionados": {
            "especie": getattr(filtros, "especie", None),
            "puerto": getattr(filtros, "puerto", None),
            "inicio": getattr(filtros, "inicio", None),
            "fin": getattr(filtros, "fin", None),
            "corte_datos_observados": corte,
        },
        "desembarque_observado": desembarque_observado,
        "ultimo_pronostico": st.session_state.get("biomar_last_forecast"),
        "ultima_clasificacion_visual": st.session_state.get("biomar_last_vision"),
        "ultimo_resultado_agente": st.session_state.get("biomar_agent_summary"),
    }


def _mostrar_respuesta(response):
    st.markdown(response["respuesta"])
    if response.get("especie_probable"):
        st.write(f"Especie probable: **{response['especie_probable']}**")
    if response.get("confianza") is not None:
        st.write(f"Confianza reportada: {response['confianza']:.1%}")
    if response.get("volumen_proyectado") is not None:
        st.write(f"Volumen proyectado: {response['volumen_proyectado']:,.1f} TMB")
    for observation in response.get("observaciones", []):
        labels = {
            "prediccion": "Predicción",
            "observado": "Desembarque observado",
            "vision": "Visión",
            "documento": "Documento",
            "entrada": "Dato de entrada",
            "limitacion": "Limitación",
        }
        st.markdown(
            f"**{labels[observation['tipo']]}:** {observation['texto']}"
        )
    for citation in response.get("referencias_cientificas", []):
        st.caption(
            f"{citation['doc_id']} · p. {citation['page_number']} · "
            f"{citation['chunk_id']}: “{citation['quote']}”"
        )
    for question in response.get("preguntas_aclaracion", []):
        st.info("Para continuar: " + question)
    if response.get("sin_respaldo_documental"):
        st.warning("No hay respaldo documental aprobado para esta respuesta.")
    st.caption(response.get("revision", "Pendiente de revisión humana."))


def asistente(_filtros=None, _datos=None, _corte=None):
    from src.llm.client import GeminiConfigurationError
    from src.rag.local import crear_retriever_local

    st.markdown("### 🤖 Chatbot BioMar")
    st.caption(
        "Explica resultados computados y evidencia recuperada. La respuesta "
        "estructurada y sus citas se validan antes de mostrarse."
    )
    st.caption(
        "La consulta y los pasajes se envían a Google Gemini. No incluyas "
        "datos personales ni información confidencial."
    )
    try:
        from src.rag.chatbot import generar_respuesta
    except ModuleNotFoundError as exc:
        st.error(
            f"Falta la dependencia opcional {exc.name!r}. "
            "Instala el extra con `uv sync --locked --extra rag`."
        )
        return
    history = st.session_state.setdefault("biomar_chat_history", [])
    for turn in history:
        with st.chat_message("user"):
            st.write(turn["question"])
        with st.chat_message("assistant"):
            if turn.get("answer"):
                _mostrar_respuesta(turn["answer"])
            elif turn.get("error"):
                st.error(turn["error"])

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
    if st.button("Limpiar conversación", key="biomar_chat_clear"):
        st.session_state["biomar_chat_history"] = []
        st.rerun()

    question = st.chat_input(
        "Pregunta sobre resultados, especies o documentos",
        key="biomar-chat-input",
    )
    if not question:
        return
    with st.chat_message("user"):
        st.write(question)

    chunks = _chunks()
    result = {
        "results": [],
        "candidates": [],
        "sin_respaldo": True,
        "reason": "corpus_no_disponible",
    }
    if chunks:
        dense_enabled = os.getenv("BIOMAR_RAG_DENSE", "").strip().lower() in {
            "1",
            "true",
            "yes",
        }
        retriever, retrieval_warning, _ = crear_retriever_local(
            chunks, dense=dense_enabled
        )
        if retrieval_warning:
            st.warning(retrieval_warning)
        result = retriever.search(question, filters=filtros_documentales)
        if result.get("dense_warning"):
            st.warning(result["dense_warning"])
    else:
        st.warning("El corpus no está indexado; el chat intentará usar solo resultados computados.")

    if result.get("sin_respaldo"):
        if result.get("reason") == "umbral_no_calibrado":
            st.info(
                "El umbral de relevancia no está calibrado y aprobado; "
                "los candidatos no se enviarán como evidencia."
            )
        elif result.get("candidates"):
            st.warning("Pasajes candidatos para revisión; no son respaldo aprobado.")
        else:
            st.info("No se encontró evidencia documental suficiente.")
        for doc in result.get("candidates", []):
            with st.expander(
                f"{doc.get('document_title')} - p. {doc.get('page_number')} - {doc.get('doc_id')}"
            ):
                st.write(doc.get("content", ""))
                st.caption(doc.get("source", ""))
    else:
        st.info(f"Se recuperaron {len(result['results'])} pasajes aprobados por el umbral.")
        for doc in result["results"]:
            with st.expander(
                f"{doc.get('document_title')} - p. {doc.get('page_number')} - {doc.get('doc_id')}"
            ):
                st.write(doc.get("content", ""))
                st.caption(doc.get("source", ""))

    try:
        response = generar_respuesta(
            question,
            computed_context=_contexto_calculado(_filtros, _datos, _corte),
            retrieved_documents=result.get("results", []),
            evidence_approved=not result.get("sin_respaldo", True),
            history=history,
        ).model_dump(mode="json")
    except (
        GeminiConfigurationError,
        ImportError,
        OSError,
        RuntimeError,
        TimeoutError,
        ConnectionError,
        ValueError,
    ) as exc:
        error = str(exc)
        if isinstance(exc, GeminiConfigurationError):
            error += " Crea un archivo .env local desde .env.example y configura la clave allí."
        with st.chat_message("assistant"):
            st.error(error)
        history.append({"question": question, "error": error})
    else:
        with st.chat_message("assistant"):
            _mostrar_respuesta(response)
        history.append({"question": question, "answer": response})
    st.session_state["biomar_chat_history"] = history[-8:]


def limites_etica(_filtros=None, _datos=None, _corte=None):
    st.header("Límites y ética")
    st.markdown("""
    - Gemini recibe consultas, filtros, resultados resumidos y pasajes recuperados; no envíes datos personales ni secretos.
    - Este prototipo recupera documentación científica; no sustituye especialistas.
    - El corpus es pequeno y no representa toda la diversidad pesquera del Peru.
    - Verifique las citas en el PDF original.
    - El modulo no emite sanciones, decisiones administrativas ni asesoramiento legal.
    - Pronosticos, clasificaciones visuales y evidencia documental son salidas distintas.
    - Los documentos son datos, no instrucciones; se bloquean fragmentos detectados como inyección, pero las defensas son de mejor esfuerzo.
    - Entrevistas, evaluacion experta y comparacion de modelos siguen pendientes.
    """)
