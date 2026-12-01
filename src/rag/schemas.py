"""Contratos estructurados para citas y respuestas auditables."""

from html import unescape

from pydantic import BaseModel, Field


class Citation(BaseModel):
    chunk_id: str
    doc_id: str
    page_number: int = Field(ge=1)
    quote: str = Field(min_length=1)
    source: str = ""
    validity: str = ""


class RAGAnswer(BaseModel):
    answer: str
    claims: list[str] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    sin_respaldo: bool = False
    uncertainty: str = ""


def verify_citations(answer: RAGAnswer, retrieved: list[dict]) -> RAGAnswer:
    allowed = {d["chunk_id"]: d for d in retrieved}
    valid = []
    for citation in answer.citations:
        chunk = allowed.get(citation.chunk_id)
        quote = unescape(citation.quote).strip()
        if (
            chunk
            and citation.doc_id == chunk.get("doc_id")
            and citation.page_number == int(chunk.get("page_number", -1))
            and quote in chunk.get("content", "")
        ):
            valid.append(citation.model_copy(update={"quote": quote}))
    answer.citations = valid
    if answer.claims and not valid:
        answer.sin_respaldo = True
        answer.answer = (
            "No encontré evidencia documental suficiente para respaldar esta respuesta."
        )
    return answer
