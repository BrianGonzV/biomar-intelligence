<<<<<<< HEAD
"""Benchmark offline de ranking; no genera respuestas LLM ni valida etiquetas."""
=======
"""Compara BM25, recuperación densa y RRF con el set versionado de preguntas."""
>>>>>>> c0ace0b (etapa 4)

from __future__ import annotations

import argparse
import csv
<<<<<<< HEAD
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from src.rag.evaluation import evaluate
from src.rag.local import CHUNKS_PATH, cargar_chunks, crear_retriever_local
from src.rag.retriever import HybridRetriever

RAIZ = Path(__file__).resolve().parents[2]
CASES_PATH = RAIZ / "eval/rag_eval.csv"
OUTPUT_PATH = RAIZ / "eval/rag_retrieval_benchmark.json"


def cargar_casos(path: Path = CASES_PATH) -> list[dict[str, str]]:
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def validar_referencias_casos(
    chunks: list[dict[str, Any]], cases: list[dict[str, str]]
) -> None:
    by_id = {str(chunk["chunk_id"]): chunk for chunk in chunks}
    for case in cases:
        question_id = case.get("question_id", "sin_id")
        chunk_ids = [
            chunk_id
            for chunk_id in case.get("expected_chunks", "").split("|")
            if chunk_id
        ]
        missing = [chunk_id for chunk_id in chunk_ids if chunk_id not in by_id]
        if missing:
            raise ValueError(
                f"{question_id}: expected_chunks no existe en el corpus: {missing}."
            )
        expected_doc = case.get("expected_doc_id", "")
        expected_page = case.get("expected_page", "")
        if expected_doc or expected_page:
            if not expected_doc or not expected_page or not chunk_ids:
                raise ValueError(
                    f"{question_id}: la cita esperada requiere documento, página "
                    "y al menos un chunk etiquetado."
                )
            has_expected_citation = any(
                by_id[chunk_id].get("doc_id") == expected_doc
                and str(by_id[chunk_id].get("page_number")) == str(expected_page)
                for chunk_id in chunk_ids
            )
            if not has_expected_citation:
                raise ValueError(
                    f"{question_id}: expected_doc_id/expected_page no corresponden "
                    "a ninguno de sus chunks esperados."
                )


def ejecutar_benchmark(
    chunks: list[dict[str, Any]],
    cases: list[dict[str, str]],
    *,
    dense: bool = False,
    index_path: Path | None = None,
) -> dict[str, Any]:
    validar_referencias_casos(chunks, cases)
    bm25 = HybridRetriever(chunks)
    if index_path is None:
        hybrid, dense_warning, dense_only = crear_retriever_local(
            chunks, dense=dense
        )
    else:
        hybrid, dense_warning, dense_only = crear_retriever_local(
            chunks, dense=dense, index_path=index_path
        )
    systems = {
        "bm25": evaluate(bm25, cases),
        "hybrid": evaluate(hybrid, cases),
    }
    if dense and dense_only is not None:
        systems["dense"] = evaluate(dense_only, cases)
    else:
        systems["dense"] = {
            "status": "not_available",
            "reason": (
                dense_warning
                if dense
                else "La opción --dense no fue solicitada."
            ),
        }
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "n_questions": len(cases),
        "n_labeled_questions": sum(bool(row.get("expected_chunks")) for row in cases),
        "n_unique_relevant_chunks": len(
            {
                chunk_id
                for row in cases
                for chunk_id in row.get("expected_chunks", "").split("|")
                if chunk_id
            }
        ),
        "labels_verified": False,
        "answers_with_llm": "not_run",
        "systems": systems,
        "hybrid_mode": (
            "dense+bm25"
            if dense_only is not None
            else "bm25_fallback"
            if dense
            else "bm25"
        ),
        "retrieval_warning": dense_warning,
        "limitations": [
            "Las métricas de ranking dependen de expected_chunks y sus etiquetas no están verificadas.",
            "El rechazo semántico no está calibrado; el indicador de respaldo denso solo detecta si hubo resultados.",
            "No se ejecutaron respuestas con/sin LLM, exactitud de citas ni revisión manual.",
        ],
    }
=======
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
>>>>>>> c0ace0b (etapa 4)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
<<<<<<< HEAD
    parser.add_argument("--chunks", type=Path, default=CHUNKS_PATH)
    parser.add_argument("--questions", type=Path, default=CASES_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument(
        "--dense",
        action="store_true",
        help="Compara con índice y modelo ya descargados localmente; no descarga modelos.",
    )
    args = parser.parse_args()
    chunks = cargar_chunks(args.chunks)
    if not chunks:
        raise SystemExit("El corpus RAG está vacío; ejecute make index-rag primero.")
    result = ejecutar_benchmark(
        chunks,
        cargar_casos(args.questions),
        dense=args.dense,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
=======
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
>>>>>>> c0ace0b (etapa 4)


if __name__ == "__main__":
    main()
