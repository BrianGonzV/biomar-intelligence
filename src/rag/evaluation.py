"""Métricas reproducibles de ranking; no implican calidad experimental del corpus."""

from __future__ import annotations

import math


def ranking_metrics(ranked_ids: list[str], relevant_ids: set[str], k: int = 5) -> dict:
    top = ranked_ids[:k]
    hits = [1 if item in relevant_ids else 0 for item in top]
    rr = next((1 / (i + 1) for i, hit in enumerate(hits) if hit), 0.0)
    dcg = sum(hit / math.log2(i + 2) for i, hit in enumerate(hits))
    ideal_n = min(len(relevant_ids), k)
    idcg = sum(1 / math.log2(i + 2) for i in range(ideal_n))
    return {
        f"hit@{k}": int(any(hits)),
        f"recall@{k}": sum(hits) / len(relevant_ids) if relevant_ids else 0.0,
        "mrr": rr,
        f"ndcg@{k}": dcg / idcg if idcg else 0.0,
    }


def evaluate(retriever, cases: list[dict], k: int = 5) -> dict:
    rows = []
    ranked_cases = []
    negative_cases = []
    calibrated_flags = []
    for case in cases:
        result = retriever.search(case["question"], k=k)
        relevant = {x for x in str(case.get("expected_chunks", "")).split("|") if x}
        candidates = result.get("candidates")
        if candidates is None:
            candidates = result["results"]
        metrics = (
            ranking_metrics([x["chunk_id"] for x in candidates], relevant, k)
            if relevant
            else {}
        )
        row = {
            "question_id": case["question_id"],
            "sin_respaldo": result["sin_respaldo"],
            "candidate_count": len(candidates),
            **metrics,
        }
        rows.append(row)
        if "threshold_calibrated" in result:
            calibrated_flags.append(result["threshold_calibrated"])
        if relevant:
            ranked_cases.append(row)
        elif case.get("question_type") in {"sin_respaldo", "adversarial", "ambigua", "vigencia"}:
            negative_cases.append(row)
    threshold_calibrated = (
        all(calibrated_flags) if calibrated_flags else None
    )
    ranking_metric_keys = (
        [
            key
            for key in ranked_cases[0]
            if key not in {"question_id", "sin_respaldo", "candidate_count"}
        ]
        if ranked_cases
        else []
    )
    return {
        "n": len(rows),
        "n_ranking": len(ranked_cases),
        "ranking_metrics": {
            key: sum(row[key] for row in ranked_cases) / len(ranked_cases)
            for key in ranking_metric_keys
        } if ranked_cases else {},
        "n_negative_cases": len(negative_cases),
        "threshold_calibrated": threshold_calibrated,
        "decision_metrics_status": (
            "threshold_approved"
            if threshold_calibrated is True
            else "unavailable_until_threshold_approved"
        ),
        "positive_acceptance_rate": (
            sum(not row["sin_respaldo"] for row in ranked_cases) / len(ranked_cases)
            if ranked_cases and threshold_calibrated is True
            else None
        ),
        "rechazo_correcto_rate": (
            sum(row["sin_respaldo"] for row in negative_cases) / len(negative_cases)
            if negative_cases and threshold_calibrated is True
            else None
        ),
        "candidate_retrieval_rate_positive": (
            sum(row["candidate_count"] > 0 for row in ranked_cases)
            / len(ranked_cases)
            if ranked_cases
            else None
        ),
        "candidate_retrieval_rate_negative": (
            sum(row["candidate_count"] > 0 for row in negative_cases)
            / len(negative_cases)
            if negative_cases
            else None
        ),
        "rows": rows,
        "warning": "Solo interpretable si las etiquetas fueron verificadas; no es resultado de evaluación automática.",
    }
