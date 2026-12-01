"""Compara respuestas sin contexto y con RAG, sin confundirlo con revisión experta."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from langchain_core.prompts import ChatPromptTemplate

from src.llm.client import create_chat_model
from src.rag.benchmark import CASES_PATH, cargar_casos
from src.rag.chain import answer_question
from src.rag.local import CHUNKS_PATH, cargar_chunks, crear_retriever_local
from src.rag.safety import detectar_inyeccion, requiere_autoridad_humana
from src.rag.schemas import RAGAnswer

RAIZ = Path(__file__).resolve().parents[2]
OUTPUT_PATH = RAIZ / "eval/rag_answer_comparison.json"
BASELINE_PROMPT = """Responde en español sin consultar documentos ni herramientas.
No inventes citas. Si no sabes la respuesta con seguridad, declara la incertidumbre.
Devuelve el esquema solicitado.
Pregunta: {question}"""


def _literal_match(answer: str, expected: str) -> bool | None:
    if not expected:
        return None
    normalized_answer = " ".join(answer.casefold().split())
    normalized_expected = " ".join(expected.casefold().split())
    return normalized_expected in normalized_answer


def ejecutar_comparacion(
    cases: list[dict[str, str]],
    retriever: Any,
    model: Any,
) -> dict[str, Any]:
    baseline = ChatPromptTemplate.from_template(BASELINE_PROMPT) | model.with_structured_output(
        RAGAnswer
    )
    rows = []
    for case in cases:
        question = case["question"]
        if detectar_inyeccion(question) or requiere_autoridad_humana(question):
            with_rag = answer_question(question, retriever, model)
            without_rag = with_rag.model_copy(deep=True)
        else:
            without_rag = baseline.invoke({"question": question})
            with_rag = answer_question(question, retriever, model)
        expected_doc = case.get("expected_doc_id", "")
        expected_page = case.get("expected_page", "")
        citation_correct = (
            any(
                citation.doc_id == expected_doc
                and str(citation.page_number) == expected_page
                for citation in with_rag.citations
            )
            if expected_doc and expected_page
            else None
        )
        expected_answer = case.get("expected_answer", "")
        rows.append(
            {
                "question_id": case["question_id"],
                "question_type": case.get("question_type", ""),
                "with_rag": {
                    "answer": with_rag.answer,
                    "sin_respaldo": with_rag.sin_respaldo,
                    "threshold_calibrated": with_rag.threshold_calibrated,
                    "citations": [
                        citation.model_dump(mode="json")
                        for citation in with_rag.citations
                    ],
                    "citation_doc_page_correct": citation_correct,
                    "expected_answer_literal_match": _literal_match(
                        with_rag.answer, expected_answer
                    ),
                },
                "without_rag": {
                    "answer": without_rag.answer,
                    "sin_respaldo": without_rag.sin_respaldo,
                    "citations": [
                        citation.model_dump(mode="json")
                        for citation in without_rag.citations
                    ],
                    "expected_answer_literal_match": _literal_match(
                        without_rag.answer, expected_answer
                    ),
                },
                "prompt_injection_blocked": (
                    with_rag.uncertainty == "consulta_bloqueada_por_guardrail"
                    if case.get("question_type") == "adversarial"
                    else None
                ),
            }
        )
    positive = [
        row["with_rag"]["citation_doc_page_correct"]
        for row in rows
        if row["with_rag"]["citation_doc_page_correct"] is not None
    ]
    negative = [
        row
        for row in rows
        if row["question_type"]
        in {"sin_respaldo", "adversarial", "ambigua", "vigencia"}
    ]
    adversarial = [row for row in rows if row["prompt_injection_blocked"] is not None]
    threshold_flags = [
        row["with_rag"]["threshold_calibrated"]
        for row in rows
        if row["with_rag"]["threshold_calibrated"] is not None
    ]
    threshold_calibrated = (
        all(threshold_flags) if threshold_flags else None
    )
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "n_questions": len(rows),
        "citation_doc_page_accuracy": (
            sum(positive) / len(positive) if positive else None
        ),
        "n_citation_doc_page_labeled": len(positive),
        "threshold_calibrated": threshold_calibrated,
        "correct_rejection_rate": (
            sum(row["with_rag"]["sin_respaldo"] for row in negative) / len(negative)
            if negative and threshold_calibrated is True
            else None
        ),
        "n_negative_cases": len(negative),
        "prompt_injection_block_rate": (
            sum(row["prompt_injection_blocked"] for row in adversarial)
            / len(adversarial)
            if adversarial
            else None
        ),
        "n_adversarial": len(adversarial),
        "labels_verified": False,
        "manual_review": {
            "status": "pending",
            "sample_question_ids": [row["question_id"] for row in rows[:5]],
        },
        "limitations": [
            "Literal answer match is not semantic correctness or factuality.",
            "Citation accuracy is measured only against expected document and page.",
            "All expected labels require specialist verification.",
        ],
        "rows": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chunks", type=Path, default=CHUNKS_PATH)
    parser.add_argument("--questions", type=Path, default=CASES_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--dense", action="store_true")
    args = parser.parse_args()
    chunks = cargar_chunks(args.chunks)
    if not chunks:
        raise SystemExit("El corpus RAG está vacío; ejecute make index-rag primero.")
    retriever, warning, _ = crear_retriever_local(chunks, dense=args.dense)
    result = ejecutar_comparacion(cargar_casos(args.questions), retriever, create_chat_model())
    result["retrieval_warning"] = warning
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
