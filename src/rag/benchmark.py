"""Benchmark offline de ranking; no genera respuestas LLM ni valida etiquetas."""

from __future__ import annotations

import argparse
import csv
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
            "Este benchmark no aplica los guardrails de dominio, inyección ni autoridad previos al retrieval.",
            "No se ejecutaron respuestas con/sin LLM, exactitud de citas ni revisión manual.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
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


if __name__ == "__main__":
    main()
