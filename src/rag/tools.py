"""Herramientas de dominio para que el agente externo integre sin acoplamiento."""

from __future__ import annotations

from src.rag.retriever import HybridRetriever


def buscar_ficha_especie(
    nombre: str, retriever: HybridRetriever, *, k: int = 5
) -> dict:
    """Busca evidencia de identificación; devuelve citas candidatas y estado de soporte."""
    if not nombre or not nombre.strip():
        return {"sin_respaldo": True, "results": [], "reason": "nombre_especie_vacio"}
    return retriever.search(nombre.strip(), k=k)
