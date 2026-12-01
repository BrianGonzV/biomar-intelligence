"""Compara BM25, recuperación densa y RRF con el set versionado de preguntas."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
from pathlib import Path

from src.rag.embeddings import ChromaStore, SentenceTransformerEmbedder
from src.rag.evaluation import (
    evaluate,
    evaluate_abstention_threshold,
    evaluate_citation_comparison,
    evaluate_ranking,
)
from src.rag.retriever import BM25Index, HybridRetriever


class _DenseOnlyRetriever:
    def __init__(self, search_fn):
        self.search_fn = search_fn

    def search(self, question: str, *, k: int = 5) -> dict:
        results = self.search_fn(question, k, None)
        return {"results": results, "sin_respaldo": not bool(results)}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_chunks(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _read_cases(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def ejecutar_benchmark(
    chunks_path: Path,
    questions_path: Path,
    output_path: Path,
    db_root: Path,
    *,
    models: tuple[str, ...] = ("bge-m3", "multilingual-e5"),
    k: int = 5,
) -> dict:
    chunks_path, questions_path = Path(chunks_path), Path(questions_path)
    output_path, db_root = Path(output_path), Path(db_root)
    documents, cases = _read_chunks(chunks_path), _read_cases(questions_path)
    lexical = BM25Index(documents)
    resultado = {
        "corpus": {
            "chunks_path": chunks_path.as_posix(),
            "chunks_sha256": _sha256(chunks_path),
            "n_chunks": len(documents),
        },
        "questions": {
            "path": questions_path.as_posix(),
            "sha256": _sha256(questions_path),
            "n": len(cases),
        },
        "k": k,
        "bm25": evaluate_ranking(
            lambda query, limit: lexical.search(query, k=limit), cases, k
        ),
        "dense": {},
        "hybrid": {},
        "threshold": {
            "rrf": 0.012,
            "status": "inicial_no_calibrado",
            "calibration": {
                "bm25": evaluate_abstention_threshold(
                    HybridRetriever(documents, threshold=0.0), cases, k
                )
            },
        },
        "citation_evaluation": {
            "bm25": evaluate_citation_comparison(
                HybridRetriever(documents), cases, k
            )
        },
    }
    for model_name in models:
        embedder = SentenceTransformerEmbedder(model_name)
        start = time.perf_counter()
        embeddings = embedder.encode([item["content"] for item in documents])
        indexing_seconds = time.perf_counter() - start
        collection = f"biomar_rag_{resultado['corpus']['chunks_sha256'][:12]}"
        db_path = db_root / model_name
        store = ChromaStore(str(db_path), collection=collection)
        store.add(documents, embeddings)

        def dense_search(
            query: str,
            limit: int,
            filters: dict | None = None,
            *,
            model_embedder: SentenceTransformerEmbedder = embedder,
            vector_store: ChromaStore = store,
        ) -> list[dict]:
            vector = model_embedder.encode([query], query=True)[0]
            return vector_store.search(vector, k=limit, where=filters)

        resultado["dense"][model_name] = {
            "model": embedder.model_name,
            "index_path": db_path.as_posix(),
            "collection": collection,
            "indexing_seconds": indexing_seconds,
            "ranking": evaluate_ranking(
                lambda query, limit: dense_search(query, limit), cases, k
            ),
        }
        resultado["citation_evaluation"].setdefault("dense", {})[
            model_name
        ] = evaluate_citation_comparison(
            _DenseOnlyRetriever(dense_search), cases, k
        )
        hybrid = HybridRetriever(documents, dense_search=dense_search)
        resultado["hybrid"][model_name] = evaluate(hybrid, cases, k)
        resultado["citation_evaluation"].setdefault("hybrid", {})[
            model_name
        ] = evaluate_citation_comparison(hybrid, cases, k)
        resultado["threshold"]["calibration"].setdefault("hybrid", {})[
            model_name
        ] = evaluate_abstention_threshold(
            HybridRetriever(documents, dense_search=dense_search, threshold=0.0),
            cases,
            k,
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return resultado


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chunks", type=Path, default=Path("data/corpus_chunks/chunks_500.jsonl"))
    parser.add_argument("--questions", type=Path, default=Path("eval/rag_eval.csv"))
    parser.add_argument("--output", type=Path, default=Path("eval/rag_retrieval_benchmark.json"))
    parser.add_argument("--db-root", type=Path, default=Path("data/vectorstore"))
    model_group = parser.add_mutually_exclusive_group()
    model_group.add_argument(
        "--models",
        nargs="+",
        choices=["bge-m3", "multilingual-e5"],
    )
    model_group.add_argument(
        "--bm25-only",
        action="store_true",
        help="Ejecuta solo BM25 y no descarga ni carga modelos densos.",
    )
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()
    result = ejecutar_benchmark(
        args.chunks,
        args.questions,
        args.output,
        args.db_root,
        models=()
        if args.bm25_only
        else tuple(args.models or ("bge-m3", "multilingual-e5")),
        k=args.k,
    )
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
