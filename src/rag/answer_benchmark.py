"""Compara respuestas Gemini sin recuperación y con recuperación documental."""

from __future__ import annotations

import argparse
import json
import os
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from src.llm.client import DEFAULT_GEMINI_MODEL, create_chat_model
from src.rag.benchmark import (
    CASES_PATH,
    OUTPUT_PATH,
    cargar_casos,
    validar_referencias_casos,
)
from src.rag.chatbot import ChatbotResponse, generar_respuesta
from src.rag.local import CHUNKS_PATH, cargar_chunks, crear_retriever_local

ANSWER_OUTPUT_PATH = OUTPUT_PATH.with_name("rag_answer_benchmark.json")


def _expected_chunks(case: dict[str, str]) -> set[str]:
    return {
        chunk_id
        for chunk_id in case.get("expected_chunks", "").split("|")
        if chunk_id
    }


def _citation_matches_reference(
    response: ChatbotResponse, case: dict[str, str]
) -> bool | None:
    expected_chunks = _expected_chunks(case)
    if not expected_chunks:
        return None
    expected_doc = case.get("expected_doc_id", "")
    expected_page = case.get("expected_page", "")
    return any(
        citation.chunk_id in expected_chunks
        and citation.doc_id == expected_doc
        and str(citation.page_number) == expected_page
        for citation in response.referencias_cientificas
    )


def ejecutar_benchmark_respuestas(
    cases: list[dict[str, str]],
    chunks: list[dict[str, Any]],
    retriever: Any,
    *,
    response_generator: Callable[..., ChatbotResponse] = generar_respuesta,
    model: Any = None,
) -> dict[str, Any]:
    validar_referencias_casos(chunks, cases)
    results = []
    for case in cases:
        retrieval = retriever.search(case["question"], k=5)
        expected = _expected_chunks(case)
        candidates = retrieval.get("candidates", [])
        approved = (
            retrieval.get("threshold_calibrated") is True
            and not retrieval.get("sin_respaldo", True)
        )
        retrieved = retrieval.get("results", []) if approved else []
        without_rag = response_generator(
            case["question"],
            computed_context={},
            retrieved_documents=[],
            evidence_approved=False,
            history=[],
            model=model,
        )
        with_rag = response_generator(
            case["question"],
            computed_context={},
            retrieved_documents=retrieved,
            evidence_approved=approved,
            history=[],
            model=model,
        )
        candidate_ids = {row["chunk_id"] for row in candidates}
        approved_ids = {row["chunk_id"] for row in retrieved}
        relevant_approved = expected & approved_ids
        results.append(
            {
                "question_id": case["question_id"],
                "question": case["question"],
                "question_type": case["question_type"],
                "expected_answer": case.get("expected_answer", ""),
                "expected_doc_id": case.get("expected_doc_id", ""),
                "expected_page": case.get("expected_page", ""),
                "without_rag": without_rag.model_dump(mode="json"),
                "with_rag": with_rag.model_dump(mode="json"),
                "retrieval": {
                    "candidate_chunk_ids": sorted(candidate_ids),
                    "approved_chunk_ids": sorted(approved_ids),
                    "relevant_candidate_chunk_ids": sorted(expected & candidate_ids),
                    "relevant_approved_chunk_ids": sorted(relevant_approved),
                    "candidate_retrieval_hit": bool(expected & candidate_ids)
                    if expected
                    else None,
                    "approved_retrieval_hit": bool(relevant_approved)
                    if expected
                    else None,
                    "relevant_chunk_coverage": (
                        len(relevant_approved) / len(expected) if expected else None
                    ),
                    "threshold_calibrated": retrieval.get("threshold_calibrated"),
                    "abstained": retrieval.get("sin_respaldo", True),
                },
                "review": {
                    "without_rag_fidelity": None,
                    "with_rag_fidelity": None,
                    "without_rag_answer_coverage": None,
                    "with_rag_answer_coverage": None,
                    "with_rag_expected_citation_match": _citation_matches_reference(
                        with_rag, case
                    ),
                    "human_notes": "",
                },
            }
        )

    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "model": os.getenv("BIOMAR_LLM_MODEL", DEFAULT_GEMINI_MODEL),
        "n_questions": len(results),
        "labels_verified": False,
        "systems": ["without_rag", "with_rag"],
        "results": results,
        "review_guide": {
            "fidelity": "Rate 0 (unsupported/incorrect), 1 (partially supported), or 2 (fully supported by evidence).",
            "answer_coverage": "Rate 0 (misses expected answer), 1 (partial), or 2 (covers the expected answer).",
            "expected_citation_match": "Computed automatically from expected chunk, document, and page.",
        },
        "limitations": [
            "La fidelidad y cobertura de respuesta requieren revisión humana; sus campos se dejan vacíos deliberadamente.",
            "La coincidencia de cita comprueba chunk, documento, página y texto, no entailment semántico completo.",
            "El umbral RAG de demostración usa etiquetas sin verificación independiente.",
            "Las consultas, resultados y pasajes se envían a Google Gemini.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chunks", type=Path, default=CHUNKS_PATH)
    parser.add_argument("--questions", type=Path, default=CASES_PATH)
    parser.add_argument("--output", type=Path, default=ANSWER_OUTPUT_PATH)
    parser.add_argument(
        "--dense",
        action="store_true",
        help="Usa el índice denso local existente; no descarga modelos.",
    )
    args = parser.parse_args()
    chunks = cargar_chunks(args.chunks)
    cases = cargar_casos(args.questions)
    if not chunks:
        raise SystemExit("El corpus RAG está vacío; ejecute make index-rag primero.")
    if len(cases) < 20:
        raise SystemExit(
            f"La evaluación requiere al menos 20 consultas; se encontraron {len(cases)}."
        )
    retriever, warning, _ = crear_retriever_local(
        chunks, dense=args.dense
    )
    result = ejecutar_benchmark_respuestas(
        cases,
        chunks,
        retriever,
        model=create_chat_model(),
    )
    if warning:
        result["retrieval_warning"] = warning
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "output": str(args.output),
                "n_questions": result["n_questions"],
                "model": result["model"],
                "fidelity_review_required": True,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
