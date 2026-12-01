"""Recuperación híbrida lexical + vectorial con RRF y rechazo por evidencia."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Callable

_ALIAS_ESPECIES = {
    alias.casefold(): tags
    for tags in (
        ("POTA", "Dosidicus gigas"),
        ("CONCHA DE ABANICO", "Argopecten purpuratus"),
        ("MERLUZA", "Merluccius gayi", "Merluccius gayi peruanus", "PECES"),
        ("JUREL", "Trachurus murphyi", "PECES"),
    )
    for alias in tags
}


def _tokens(text: str) -> list[str]:
    return re.findall(r"[\wáéíóúüñ]+", text.lower(), flags=re.UNICODE)


def _species_tags(value) -> tuple[str, ...]:
    return _ALIAS_ESPECIES.get(str(value).strip().casefold(), (str(value),))


def _expand_filters(filters: dict | None) -> dict | None:
    if not filters or not filters.get("species"):
        return filters
    tags = _species_tags(filters["species"])
    if len(tags) == 1:
        return filters
    expanded = dict(filters)
    expanded.pop("species")
    expanded["$or"] = [{"species": tag} for tag in tags]
    return expanded


class BM25Index:
    def __init__(self, documents: list[dict], k1: float = 1.5, b: float = 0.75):
        self.documents = documents
        self.k1, self.b = k1, b
        self.terms = [_tokens(d.get("content", "")) for d in documents]
        self.lengths = [len(t) for t in self.terms]
        self.avgdl = sum(self.lengths) / max(len(self.lengths), 1)
        self.df = Counter(term for terms in self.terms for term in set(terms))

    def search(
        self, query: str, k: int = 10, filters: dict | None = None
    ) -> list[dict]:
        q = set(_tokens(query))
        scored = []
        for i, doc in enumerate(self.documents):
            if not _matches(doc, filters):
                continue
            score = 0.0
            counts = Counter(self.terms[i])
            length = self.lengths[i]
            for term in q:
                tf = counts[term]
                if tf:
                    idf = math.log(
                        1
                        + (len(self.documents) - self.df[term] + 0.5)
                        / (self.df[term] + 0.5)
                    )
                    score += (
                        idf
                        * tf
                        * (self.k1 + 1)
                        / (
                            tf
                            + self.k1
                            * (1 - self.b + self.b * length / max(self.avgdl, 1))
                        )
                    )
            if score > 0:
                scored.append((score, doc))
        return [
            dict(d, retrieval_score=float(s), retrieval_method="bm25")
            for s, d in sorted(scored, key=lambda x: x[0], reverse=True)[:k]
        ]


def _matches(doc: dict, filters: dict | None) -> bool:
    if not filters:
        return True
    alternatives = filters.get("$or", [])
    if alternatives and not any(_matches(doc, alternative) for alternative in alternatives):
        return False
    for key, value in filters.items():
        if key == "$or":
            continue
        if (
            key != "species"
            and value is not None
            and value != ""
            and doc.get(key) != value
        ):
            return False
        if key == "species" and value is not None and value != "":
            actual = doc.get(key, [])
            actual_tags = (
                actual.split("|")
                if isinstance(actual, str)
                else [str(tag) for tag in actual]
            )
            accepted = {tag.casefold() for tag in _species_tags(value)}
            if not any(tag.strip().casefold() in accepted for tag in actual_tags):
                return False
    return True


def reciprocal_rank_fusion(
    *rankings: list[dict], k: int = 60, limit: int = 10
) -> list[dict]:
    scores: dict[str, float] = {}
    docs: dict[str, dict] = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, 1):
            cid = str(doc["chunk_id"])
            docs[cid] = doc
            scores[cid] = scores.get(cid, 0.0) + 1 / (k + rank)
    return [
        dict(docs[cid], rrf_score=scores[cid])
        for cid in sorted(scores, key=scores.get, reverse=True)[:limit]
    ]


class HybridRetriever:
    """Retriever neutral respecto al proveedor; dense_search puede envolver Chroma."""

    def __init__(
        self,
        documents: list[dict],
        dense_search: Callable | None = None,
        *,
        threshold: float | None = None,
        threshold_calibrated: bool = False,
        rrf_k: int = 60,
    ):
        self.documents, self.bm25, self.dense_search = (
            documents,
            BM25Index(documents),
            dense_search,
        )
        self.threshold = threshold
        self.threshold_calibrated = threshold_calibrated
        self.rrf_k = rrf_k
        self.dense_warning = None

    def search(self, query: str, *, k: int = 5, filters: dict | None = None) -> dict:
<<<<<<< HEAD
        lexical = self.bm25.search(query, k=max(k * 3, 10), filters=filters)
        dense = []
        self.dense_warning = None
        if self.dense_search:
            try:
                dense = self.dense_search(query, max(k * 3, 10), filters)
            except (ImportError, OSError, RuntimeError) as exc:
                self.dense_warning = (
                    f"Búsqueda densa no disponible ({type(exc).__name__}); "
                    "se usó BM25."
                )
        if filters:
            dense = [d for d in dense if _matches(d, filters)]
        candidates = reciprocal_rank_fusion(lexical, dense, k=self.rrf_k, limit=k)
        supported = bool(
            candidates
            and self.threshold_calibrated
            and self.threshold is not None
            and candidates[0].get("rrf_score", 0) >= self.threshold
        )
=======
        search_filters = _expand_filters(filters)
        lexical = self.bm25.search(
            query, k=max(k * 3, 10), filters=search_filters
        )
        dense = (
            self.dense_search(query, max(k * 3, 10), search_filters)
            if self.dense_search
            else []
        )
        if filters:
            dense = [d for d in dense if _matches(d, search_filters)]
        results = reciprocal_rank_fusion(lexical, dense, k=self.rrf_k, limit=k)
        if results:
            results = [dict(d, sin_respaldo=False) for d in results]
        supported = bool(results and results[0].get("rrf_score", 0) >= self.threshold)
>>>>>>> c0ace0b (etapa 4)
        return {
            "results": candidates if supported else [],
            "candidates": candidates,
            "sin_respaldo": not supported,
            "reason": (
                None
                if supported
                else "evidencia_insuficiente"
                if self.threshold_calibrated
                else "umbral_no_calibrado"
            ),
            "query": query,
            "dense_warning": self.dense_warning,
            "threshold": self.threshold,
            "threshold_calibrated": self.threshold_calibrated,
        }
