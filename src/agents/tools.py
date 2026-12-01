<<<<<<< HEAD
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
                "threshold_calibrated": True,
            }

    return _serializar(
        answer_question(pregunta, RetrieverFijo(), create_chat_model())
    )


def crear_herramientas() -> dict[str, Any]:
    return {
        "identificar_especie": identificar_especie,
        "pronosticar_desembarque": pronosticar_desembarque,
        "buscar_ficha_especie": buscar_ficha_especie,
        "generar_reporte_monitoreo": generar_reporte_monitoreo,
        "responder_con_rag": responder_con_rag,
=======
"""Adaptadores de herramientas para el grafo del agente."""

from __future__ import annotations

import json
from pathlib import Path

from src.data.monitoreo import generar_reporte_monitoreo
from src.ml.pronostico import pronosticar_desembarque
from src.rag.retriever import HybridRetriever
from src.vision.inference import identificar_especie

RAIZ = Path(__file__).resolve().parents[2]
RUTA_CHUNKS = RAIZ / "data/corpus_chunks/chunks_500.jsonl"


def cargar_retriever(ruta: Path = RUTA_CHUNKS) -> HybridRetriever:
    """Carga el corpus local con BM25; no descarga modelos ni datos."""
    if not ruta.is_file():
        raise FileNotFoundError(f"No se encontró el corpus RAG: {ruta}")
    documentos = [
        json.loads(line)
        for line in ruta.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not documentos:
        raise ValueError(f"El corpus RAG está vacío: {ruta}")
    return HybridRetriever(documentos)


def herramientas_por_defecto(retriever: HybridRetriever) -> dict:
    """Devuelve adaptadores concretos para visión, pronóstico, RAG y monitoreo."""

    def identificar(imagen: bytes) -> dict:
        return identificar_especie(imagen).model_dump(mode="json")

    def pronosticar(especie: str, mes: str, puerto: str | None) -> dict:
        return pronosticar_desembarque(especie, mes, puerto).model_dump(mode="json")

    def buscar(especie: str) -> dict:
        return retriever.search(especie, filters={"species": especie})

    def monitorear(
        inicio: str, fin: str, puerto: str | None, especie: str
    ) -> dict:
        return generar_reporte_monitoreo(
            {
                "inicio": inicio,
                "fin": fin,
                "puerto": puerto,
                "especie": especie,
            }
        ).model_dump(mode="json")

    return {
        "identificar_especie": identificar,
        "pronosticar_desembarque": pronosticar,
        "buscar_ficha_especie": buscar,
        "generar_reporte_monitoreo": monitorear,
>>>>>>> c0ace0b (etapa 4)
    }
