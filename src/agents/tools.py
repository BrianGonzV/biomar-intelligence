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
    }
