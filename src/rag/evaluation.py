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
    for case in cases:
        result = retriever.search(case["question"], k=k)
        relevant = {x for x in str(case.get("expected_chunks", "")).split("|") if x}
        metrics = (
            ranking_metrics([x["chunk_id"] for x in result["results"]], relevant, k)
            if relevant
            else {}
        )
        row = {"question_id": case["question_id"], "sin_respaldo": result["sin_respaldo"], **metrics}
        rows.append(row)
        if relevant:
            ranked_cases.append(row)
        elif case.get("question_type") in {"sin_respaldo", "adversarial", "ambigua", "vigencia"}:
            negative_cases.append(row)
    return {
        "n": len(rows),
        "n_ranking": len(ranked_cases),
        "ranking_metrics": {
            key: sum(row[key] for row in ranked_cases) / len(ranked_cases)
            for key in ranked_cases[0]
            if key not in ("question_id", "sin_respaldo")
        } if ranked_cases else {},
        "n_sin_respaldo": len(negative_cases),
        "rechazo_correcto_rate": (
            sum(row["sin_respaldo"] for row in negative_cases) / len(negative_cases)
            if negative_cases
            else None
        ),
        "rows": rows,
        "warning": "Solo interpretable si las etiquetas fueron verificadas; no es resultado de evaluación automática.",
    }
