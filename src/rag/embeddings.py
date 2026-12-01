"""Adaptador opcional para embeddings multilingües; no descarga modelos al importar."""

from __future__ import annotations

import time

MODELOS = {"bge-m3": "BAAI/bge-m3", "multilingual-e5": "intfloat/multilingual-e5-base"}


class SentenceTransformerEmbedder:
    def __init__(
        self,
        model_name: str,
        *,
        device: str | None = None,
        local_files_only: bool = False,
    ):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError("Instala el extra RAG: uv sync --extra rag") from exc
        self.model_name = MODELOS.get(model_name, model_name)
        self.model = SentenceTransformer(
            self.model_name, device=device, local_files_only=local_files_only
        )

    def encode(self, texts: list[str], *, query: bool = False) -> list[list[float]]:
        prefix = (
            "query: "
            if query and "multilingual-e5" in self.model_name
            else ("passage: " if "multilingual-e5" in self.model_name else "")
        )
        values = self.model.encode(
            [prefix + t for t in texts],
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return values.tolist()

    def benchmark(self, texts: list[str]) -> dict:
        start = time.perf_counter()
        vectors = self.encode(texts)
        elapsed = time.perf_counter() - start
        return {
            "model": self.model_name,
            "n": len(texts),
            "seconds": elapsed,
            "dimension": len(vectors[0]) if vectors else 0,
            "device": str(self.model.device),
            "memory_bytes": "no_medido",
        }


class ChromaStore:
    def __init__(self, path: str, collection: str = "biomar_rag"):
        try:
            import chromadb
        except ImportError as exc:
            raise RuntimeError("Instala el extra RAG: uv sync --extra rag") from exc
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(
            collection, metadata={"hnsw:space": "cosine"}
        )

    def add(self, chunks: list[dict], embeddings: list[list[float]]) -> None:
        self.collection.upsert(
            ids=[c["chunk_id"] for c in chunks],
            embeddings=embeddings,
            documents=[c["content"] for c in chunks],
            metadatas=[
                {
                    k: v
                    for k, v in c.items()
                    if k not in ("content",) and isinstance(v, (str, int, float, bool))
                }
                for c in chunks
            ],
        )

    def search(
        self, vector: list[float], k: int = 10, where: dict | None = None
    ) -> list[dict]:
        raw = self.collection.query(query_embeddings=[vector], n_results=k, where=where)
        return [
            dict(
                raw["metadatas"][0][i],
                chunk_id=raw["ids"][0][i],
                content=raw["documents"][0][i],
                retrieval_score=1 - raw["distances"][0][i],
                retrieval_method="dense",
            )
            for i in range(len(raw["ids"][0]))
        ]
