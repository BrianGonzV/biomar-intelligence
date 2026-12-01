"""Recomienda un umbral de relevancia desde casos revisados por una persona."""

from __future__ import annotations

import argparse
import csv
import json
import math
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from src.rag.local import CHUNKS_PATH, cargar_chunks, crear_retriever_local

RAIZ = Path(__file__).resolve().parents[2]
CASES_PATH = RAIZ / "eval/rag_threshold_calibration.csv"
OUTPUT_PATH = RAIZ / "eval/rag_threshold_recommendation.json"


def cargar_casos_revisados(path: Path) -> list[dict[str, Any]]:
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError(
            "Agregue consultas revisadas al CSV con columnas "
            "question_id, question, expected_support, reviewed_by y reviewed_at."
        )
    for row in rows:
        if not row.get("question_id", "").strip() or not row.get("question", "").strip():
            raise ValueError("Cada caso requiere question_id y question.")
        if row.get("expected_support", "").strip().lower() not in {"true", "false"}:
            raise ValueError(
                f"expected_support inválido para {row.get('question_id', 'sin ID')}."
            )
        if not row.get("reviewed_by", "").strip() or not row.get("reviewed_at", "").strip():
            raise ValueError(
                f"Falta revisor o fecha de revisión en {row.get('question_id', 'sin ID')}."
            )
    return rows


def recomendar_umbral(retriever: Any, cases: list[dict[str, Any]]) -> dict[str, Any]:
    if not cases:
        raise ValueError("Se requiere al menos un caso de calibración revisado.")
    scores = []
    labels = []
    ids = []
    for case in cases:
        result = retriever.search(case["question"])
        candidates = result.get("candidates") or result.get("results") or []
        top = candidates[0] if candidates else {}
        score = top.get("rrf_score", top.get("retrieval_score", 0.0))
        scores.append(float(score or 0.0))
        labels.append(case["expected_support"].strip().lower() == "true")
        ids.append(case.get("question_id", ""))
    if len(set(labels)) != 2:
        raise ValueError("La calibración requiere casos positivos y negativos revisados.")

    candidates = sorted(set(scores))
    thresholds = [0.0, *candidates, math.nextafter(max(candidates), math.inf)]
    best = None
    for threshold in thresholds:
        predicted = [score >= threshold for score in scores]
        tp = sum(actual and guess for actual, guess in zip(labels, predicted))
        tn = sum(not actual and not guess for actual, guess in zip(labels, predicted))
        fp = sum(not actual and guess for actual, guess in zip(labels, predicted))
        fn = sum(actual and not guess for actual, guess in zip(labels, predicted))
        sensitivity = tp / (tp + fn)
        specificity = tn / (tn + fp)
        summary = {
            "threshold": threshold,
            "sensitivity": sensitivity,
            "specificity": specificity,
            "balanced_accuracy": (sensitivity + specificity) / 2,
            "tp": tp,
            "tn": tn,
            "fp": fp,
            "fn": fn,
        }
        if best is None or (
            summary["balanced_accuracy"],
            summary["specificity"],
            threshold,
        ) > (
            best["balanced_accuracy"],
            best["specificity"],
            best["threshold"],
        ):
            best = summary
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "n_cases": len(cases),
        "reviewers": sorted({case["reviewed_by"].strip() for case in cases}),
        "recommendation_only": True,
        "must_not_be_applied_without_independent_validation": True,
        "selected": best,
        "case_scores": [
            {
                "question_id": question_id,
                "score": score,
                "expected_support": label,
            }
            for question_id, score, label in zip(ids, scores, labels)
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=CASES_PATH)
    parser.add_argument("--chunks", type=Path, default=CHUNKS_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--dense", action="store_true")
    args = parser.parse_args()
    chunks = cargar_chunks(args.chunks)
    retriever, warning, _ = crear_retriever_local(chunks, dense=args.dense)
    result = recomendar_umbral(retriever, cargar_casos_revisados(args.cases))
    result["retrieval_warning"] = warning
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
