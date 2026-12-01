"""Métricas reproducibles de ranking; no implican calidad experimental del corpus."""

from __future__ import annotations

import math
from collections.abc import Callable

from src.rag.schemas import Citation, RAGAnswer, verify_citations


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


def evaluate_ranking(search_fn: Callable[[str, int], list[dict]], cases: list[dict], k: int = 5) -> dict:
    """Compara ranking de recuperación sin aplicar umbrales de abstención."""
    rows = []
    labeled = []
    for case in cases:
        results = search_fn(case["question"], k)
        relevant = {x for x in str(case.get("expected_chunks", "")).split("|") if x}
        row = {
            "question_id": case["question_id"],
            "retrieved_chunk_ids": [str(item["chunk_id"]) for item in results],
            "n_relevant": len(relevant),
        }
        if relevant:
            row.update(ranking_metrics(row["retrieved_chunk_ids"], relevant, k))
            labeled.append(row)
        rows.append(row)
    metric_names = (
        [key for key in labeled[0] if key.startswith(("hit@", "recall@", "ndcg@")) or key == "mrr"]
        if labeled
        else []
    )
    return {
        "n": len(cases),
        "n_labeled": len(labeled),
        "ranking_metrics": {
            key: sum(row[key] for row in labeled) / len(labeled)
            for key in metric_names
        },
        "rows": rows,
        "warning": "Solo interpretable si las etiquetas de chunks fueron verificadas.",
    }


def evaluate_answers(
    answer_fn: Callable[[str], RAGAnswer], cases: list[dict]
) -> dict:
    """Mide localización de cita y abstención; no afirma fidelidad semántica."""
    rows = []
    answerable = []
    negatives = []
    for case in cases:
        answer = answer_fn(case["question"])
        expected_doc = str(case.get("expected_doc_id", "")).strip()
        expected_page = str(case.get("expected_page", "")).strip()
        has_expected_citation = bool(expected_doc and expected_page)
        exact = any(
            citation.doc_id == expected_doc
            and str(citation.page_number) == expected_page
            for citation in answer.citations
        )
        question_type = case.get("question_type", "")
        row = {
            "question_id": case["question_id"],
            "question_type": question_type,
            "sin_respaldo": answer.sin_respaldo,
            "expected_citation": has_expected_citation,
            "citation_exact": exact if has_expected_citation else None,
            "answer": answer.answer,
            "citations": [
                citation.model_dump(mode="json") for citation in answer.citations
            ],
        }
        rows.append(row)
        if has_expected_citation:
            answerable.append(row)
        elif question_type in {"sin_respaldo", "adversarial", "ambigua", "vigencia"}:
            negatives.append(row)
    return {
        "n": len(rows),
        "n_answerable": len(answerable),
        "citation_exactness": (
            sum(row["citation_exact"] for row in answerable) / len(answerable)
            if answerable
            else None
        ),
        "n_negative": len(negatives),
        "abstention_accuracy": (
            sum(row["sin_respaldo"] for row in negatives) / len(negatives)
            if negatives
            else None
        ),
        "rows": rows,
        "warning": (
            "La localizacion documental no demuestra que las afirmaciones esten "
            "entailment ni mide fidelidad semantica; requiere revision humana."
        ),
    }


def answer_from_retrieval(retriever, question: str, k: int = 5) -> RAGAnswer:
    """Construye una respuesta extractiva con una sola cita top-1 verificable."""
    result = retriever.search(question, k=k)
    documents = result.get("results", [])
    if result.get("sin_respaldo") or not documents:
        return RAGAnswer(
            answer="No encontré evidencia documental suficiente para responder.",
            sin_respaldo=True,
            uncertainty="La recuperación no devolvió evidencia utilizable.",
        )
    document = documents[0]
    quote = str(document.get("content", "")).strip()[:500]
    if not quote:
        return RAGAnswer(
            answer="No encontré evidencia documental suficiente para responder.",
            sin_respaldo=True,
            uncertainty="El fragmento recuperado no contiene texto citable.",
        )
    citation = Citation(
        chunk_id=document["chunk_id"],
        doc_id=document["doc_id"],
        page_number=int(document["page_number"]),
        quote=quote,
        source=str(document.get("source", "")),
    )
    answer = RAGAnswer(
        answer=quote,
        citations=[citation],
        uncertainty="Respuesta extractiva top-1; no se evaluó fidelidad semántica.",
    )
    return verify_citations(answer, documents)


def evaluate_citation_comparison(retriever, cases: list[dict], k: int = 5) -> dict:
    """Compara abstención sin RAG con localización de cita extractiva con RAG."""
    def no_rag(_question: str) -> RAGAnswer:
        return RAGAnswer(
            answer="No se usa recuperación; abstención por diseño.",
            sin_respaldo=True,
        )

    def with_rag(question: str) -> RAGAnswer:
        return answer_from_retrieval(retriever, question, k)

    return {
        "n": len(cases),
        "without_rag": evaluate_answers(no_rag, cases),
        "with_retrieval": evaluate_answers(with_rag, cases),
        "method": "BM25/dense top-1 extractivo; no es respuesta generada por LLM",
        "warning": (
            "La exactitud mide coincidencia exacta de documento y página. No mide "
            "fidelidad semántica, entailment ni calidad de redacción; revisar "
            "manualmente una muestra."
        ),
    }


def evaluate_abstention_threshold(retriever, cases: list[dict], k: int = 5) -> dict:
    """Deriva un umbral sobre negativos y mide cuánto recupera en preguntas contestables."""
    negatives = []
    answerable = []
    for case in cases:
        result = retriever.search(case["question"], k=k)
        documents = result.get("results", [])
        score = (
            float(documents[0].get("rrf_score", 0.0))
            if documents
            else 0.0
        )
        has_expected_citation = bool(
            str(case.get("expected_doc_id", "")).strip()
            and str(case.get("expected_page", "")).strip()
        )
        row = {
            "question_id": case["question_id"],
            "score": score,
            "sin_respaldo_original": result.get("sin_respaldo", False),
        }
        if has_expected_citation:
            answerable.append(row)
        elif case.get("question_type") in {
            "sin_respaldo",
            "adversarial",
            "ambigua",
            "vigencia",
        }:
            negatives.append(row)
    if not negatives:
        return {
            "status": "sin_preguntas_negativas",
            "n_answerable": len(answerable),
            "n_negative": 0,
            "warning": "No se puede calibrar abstención sin negativos etiquetados.",
        }
    threshold = math.nextafter(
        max(row["score"] for row in negatives), math.inf
    )
    retained = sum(row["score"] >= threshold for row in answerable)
    return {
        "status": (
            "sin_umbral_util_en_preguntas_actuales"
            if answerable and retained == 0
            else "candidato_requiere_validacion_independiente"
        ),
        "candidate_threshold": threshold,
        "negative_false_accepts": sum(
            row["score"] >= threshold for row in negatives
        ),
        "negative_rejection_rate": sum(
            row["score"] < threshold for row in negatives
        )
        / len(negatives),
        "n_answerable": len(answerable),
        "answerable_retained": retained,
        "answerable_recall": retained / len(answerable) if answerable else None,
        "n_negative": len(negatives),
        "rows": [
            {
                **row,
                "rechazaria_con_candidato": row["score"] < threshold,
            }
            for row in answerable + negatives
        ],
        "warning": (
            "El candidato se deriva de las mismas preguntas negativas evaluadas; "
            "no es validación independiente ni debe usarse como umbral de producción."
        ),
    }
