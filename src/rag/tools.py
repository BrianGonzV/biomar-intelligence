"""Herramientas de dominio para que el agente externo integre sin acoplamiento."""

from __future__ import annotations

from langchain_core.tools import tool

from src.data.monitoreo import (
    Filtros,
)
from src.data.monitoreo import (
    generar_reporte_monitoreo as _generar_reporte_monitoreo,
)
from src.rag.retriever import HybridRetriever


def buscar_ficha_especie(
    nombre: str, retriever: HybridRetriever, *, k: int = 5
) -> dict:
    """Busca evidencia de identificación; devuelve citas candidatas y estado de soporte."""
    if not nombre or not nombre.strip():
        return {"sin_respaldo": True, "results": [], "reason": "nombre_especie_vacio"}
    return retriever.search(
        nombre.strip(), k=k, filters={"species": nombre.strip()}
    )


@tool("generar_reporte_monitoreo", args_schema=Filtros)
def generar_reporte_monitoreo(
    inicio: str,
    fin: str,
    puerto: str | None = None,
    especie: str | None = None,
) -> dict:
    """Compara desembarques observados con el mismo periodo del año anterior."""
    reporte = _generar_reporte_monitoreo(
        {"inicio": inicio, "fin": fin, "puerto": puerto, "especie": especie}
    )
    return reporte.model_dump(mode="json")
