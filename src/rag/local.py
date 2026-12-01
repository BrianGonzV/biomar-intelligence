"""Carga del corpus y de un índice denso local sin descargas implícitas."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from src.rag.retriever import HybridRetriever

RAIZ = Path(__file__).resolve().parents[2]
CHUNKS_PATH = RAIZ / "data/corpus_chunks/chunks_500.jsonl"
INDEX_PATH = RAIZ / "data/vectorstore/bge-m3"
THRESHOLD_PATH = RAIZ / "configs/rag_threshold.json"


class DenseOnlyRetriever:
    def __init__(self, dense_search):
        self.dense_search = dense_search

    def search(self, query: str, *, k: int = 5, filters: dict | None = None) -> dict:
        results = self.dense_search(query, k, filters)
        return {
            "results": results,
            "sin_respaldo": not bool(results),
            "reason": None if results else "sin_resultados_densos",
            "query": query,
        }


def cargar_chunks(path: Path = CHUNKS_PATH) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def cargar_umbral_aprobado(
    path: Path = THRESHOLD_PATH,
) -> tuple[float | None, str | None]:
    path = Path(path)
    if not path.is_file():
        return None, "Umbral RAG pendiente de calibración y aprobación humana."
    config = json.loads(path.read_text(encoding="utf-8"))
    status = config.get("status")
    demo_only = (
        status == "demo"
        and config.get("demo_only") is True
        and config.get("labels_verified") is False
    )
    approved = (
        status == "approved"
        and bool(config.get("reviewed_by"))
        and bool(config.get("reviewed_at"))
    )
    if not (approved or demo_only) or config.get("threshold") is None:
        return None, "Umbral RAG pendiente de calibración y aprobación humana."
    if config.get("score_type", "bm25") != "bm25":
        raise ValueError("El umbral RAG debe usar la métrica BM25.")
    threshold = float(config["threshold"])
    if not math.isfinite(threshold) or threshold < 0:
        raise ValueError("El umbral RAG debe ser finito y no negativo.")
    warning = (
        "Umbral RAG de demostración activo; sus etiquetas no tienen validación "
        "humana independiente."
        if demo_only
        else None
    )
    return threshold, warning


def crear_retriever_local(
    chunks: list[dict[str, Any]],
    *,
    dense: bool = False,
    model_name: str = "bge-m3",
    index_path: Path = INDEX_PATH,
    threshold_path: Path = THRESHOLD_PATH,
) -> tuple[HybridRetriever, str | None, DenseOnlyRetriever | None]:
    threshold, threshold_warning = cargar_umbral_aprobado(threshold_path)

    def crear_bm25() -> HybridRetriever:
        return HybridRetriever(
            chunks,
            threshold=threshold,
            threshold_calibrated=threshold is not None,
        )

    if not dense:
        return crear_bm25(), threshold_warning, None
    try:
        import chromadb

        from src.rag.embeddings import ChromaStore, SentenceTransformerEmbedder

        if not Path(index_path).is_dir():
            raise FileNotFoundError(f"No existe el índice denso: {index_path}")
        client = chromadb.PersistentClient(path=str(index_path))
        collections = client.list_collections()
        populated = [item for item in collections if item.count() > 0]
        preferred = next(
            (item for item in populated if item.name == "biomar_rag"), None
        )
        if preferred is not None:
            collection_name = preferred.name
        elif len(populated) == 1:
            collection_name = populated[0].name
        elif not populated:
            raise RuntimeError(f"No hay colecciones con datos en {index_path}")
        else:
            raise RuntimeError(
                f"Hay varias colecciones con datos en {index_path}; "
                "configure una colección explícita."
            )
        embedder = SentenceTransformerEmbedder(
            model_name, local_files_only=True
        )
        store = ChromaStore(str(index_path), collection=collection_name)

        def buscar_denso(query: str, k: int, filters: dict | None) -> list[dict]:
            vector = embedder.encode([query], query=True)[0]
            return store.search(vector, k=k, where=filters or None)

        hybrid = HybridRetriever(
            chunks,
            dense_search=buscar_denso,
            threshold=threshold,
            threshold_calibrated=threshold is not None,
        )
        warning = threshold_warning
        return hybrid, warning, DenseOnlyRetriever(buscar_denso)
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        warnings = [
            message
            for message in (
                threshold_warning,
                f"Índice denso no disponible ({type(exc).__name__}); se usa BM25.",
            )
            if message
        ]
        return (
            crear_bm25(),
            " ".join(warnings),
            None,
        )
