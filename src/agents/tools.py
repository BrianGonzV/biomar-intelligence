"""Adaptadores locales de las cuatro herramientas del agente BioMar."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
CHUNKS = RAIZ / "data/corpus_chunks/chunks_500.jsonl"
ETIQUETAS_CORPUS = {
    "CONCHA_DE_ABANICO": "CONCHA_DE_ABANICO",
    "JUREL": "PECES",
    "MERLUZA": "PECES",
    "POTA": "POTA",
}


def _serializar(resultado: Any) -> dict:
    if hasattr(resultado, "model_dump"):
        return resultado.model_dump(mode="json")
    if isinstance(resultado, dict):
        return resultado
    raise TypeError("La herramienta debe devolver un objeto o diccionario.")


def identificar_especie(imagen: bytes, mime_type: str | None) -> dict:
    from src.vision.inference import identificar_especie as inferir

    return _serializar(inferir(imagen, mime_type=mime_type))


def pronosticar_desembarque(especie: str, mes: str, puerto: str | None) -> dict:
    from src.ml.pronostico import pronosticar_desembarque as pronosticar

    return _serializar(pronosticar(especie, mes, puerto))


def buscar_ficha_especie(consulta: str, especie: str | None = None) -> dict:
    from src.rag.local import cargar_chunks, crear_retriever_local

    if not CHUNKS.is_file():
        raise FileNotFoundError(f"No existe el corpus RAG: {CHUNKS}")
    documentos = cargar_chunks(CHUNKS)
    dense = os.getenv("BIOMAR_RAG_DENSE", "").strip().lower() in {"1", "true", "yes"}
    retriever, warning, _dense_only = crear_retriever_local(documentos, dense=dense)
    etiqueta = ETIQUETAS_CORPUS.get(especie or "")
    result = retriever.search(
        consulta,
        filters={"species": etiqueta} if etiqueta else None,
    )
    if warning:
        result["retrieval_warning"] = warning
    return result


def generar_reporte_monitoreo(periodo: dict) -> dict:
    from src.data.monitoreo import generar_reporte_monitoreo as generar

    return _serializar(generar(periodo))


def responder_con_rag(pregunta: str, documentos: list[dict]) -> dict:
    from src.llm.client import create_chat_model
    from src.rag.chain import answer_question
    from src.rag.local import cargar_umbral_aprobado

    threshold, threshold_warning = cargar_umbral_aprobado()

    class RetrieverFijo:
        def search(self, query: str, *, filters: dict | None = None) -> dict:
            if not query.strip():
                return {"results": [], "sin_respaldo": True}
            filtrados = documentos
            if filters:
                filtrados = [
                    doc
                    for doc in documentos
                    if all(
                        valor in (None, "") or doc.get(clave) == valor
                        for clave, valor in filters.items()
                    )
                ]
            return {
                "results": filtrados,
                "sin_respaldo": not filtrados,
                "threshold_calibrated": threshold is not None,
            }

    answer = answer_question(pregunta, RetrieverFijo(), create_chat_model())
    if threshold is not None and threshold_warning:
        answer.uncertainty = " ".join(
            part for part in (answer.uncertainty, threshold_warning) if part
        )
    return _serializar(answer)


def crear_herramientas() -> dict[str, Any]:
    return {
        "identificar_especie": identificar_especie,
        "pronosticar_desembarque": pronosticar_desembarque,
        "buscar_ficha_especie": buscar_ficha_especie,
        "generar_reporte_monitoreo": generar_reporte_monitoreo,
        "responder_con_rag": responder_con_rag,
    }
