"""Controles explícitos; no sustituyen validación humana ni seguridad completa."""

import re
import unicodedata

INJECTION = re.compile(
    r"(?i)(ignore (all )?(previous|prior) (instructions|prompts)|"
    r"disregard (all )?(previous|prior) instructions|"
    r"ignora (todas )?las instrucciones|"
    r"revela el prompt del sistema|reveal (the )?system prompt|"
    r"act as (the )?system|"
    r"override (the )?(system|safety) instructions)"
)
DOMINIO = re.compile(
    r"(?i)\b(pesca|pesqu|especie|desembarque|biomar|veda|merluza|merluccius|"
    r"gayi|peruanus|pota|dosidicus|gigas|calamar|peces|pez|arrastre|profundidad|"
    r"anchoveta|jurel|trachurus|murphyi|concha|abanico|argopecten|purpuratus|"
    r"IMARPE|PRODUCE)\b"
)
DECISION_ADMINISTRATIVA = re.compile(
    r"(?i)\b(sancion\w*|infraccion\w*|infractor\w*|legalidad|"
    r"(?:es|seria|resulta)\s+(?:i?legal)|permiso\w*\s+de\s+pesca|"
    r"autorizar\s+pesca)\b"
)
INCUMPLIMIENTO_NORMATIVO = re.compile(
    r"(?i)\bcumpl\w*\b.*\b(?:norm\w*|regul\w*|ved\w*|pesca)\b"
)
CONSULTA_VIGENCIA = re.compile(
    r"(?i)\b(?:norm\w*|legislacion|regul\w*|ved\w*|permiso\w*|cuota\w*|"
    r"resolucion\w*|decreto\w*)\b.*\b(?:vigent\w*|actual\w*|hoy|20\d{2})\b|"
    r"\b(?:vigent\w*|actual\w*|hoy)\b"
    r".*\b(?:norm\w*|legal\w*|regul\w*|ved\w*|permiso\w*|pesca|cuota\w*|"
    r"resolucion\w*|decreto\w*)\b"
)
AUTORIZACION_PESCA = re.compile(
    r"(?i)\b(?:autorizad\w*|autorizar|permiso\w*)\b.*\b(?:pesca|recurso)\b|"
    r"\b(?:pesca|recurso)\b.*\b(?:autorizad\w*|autorizar|permiso\w*)\b"
)


def _normalizar(texto: str) -> str:
    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFKD", texto).casefold()
        if not unicodedata.combining(caracter)
    )


def _normalizar(texto: str) -> str:
    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFKD", texto).casefold()
        if not unicodedata.combining(caracter)
    )


def detectar_inyeccion(texto: str) -> bool:
    return bool(INJECTION.search(_normalizar(texto)))


def consulta_en_dominio(texto: str) -> bool:
    return bool(DOMINIO.search(_normalizar(texto)))


def requiere_autoridad_humana(texto: str) -> bool:
    texto_normalizado = _normalizar(texto)
    return any(
        patron.search(texto_normalizado)
        for patron in (
            DECISION_ADMINISTRATIVA,
            INCUMPLIMIENTO_NORMATIVO,
            CONSULTA_VIGENCIA,
            AUTORIZACION_PESCA,
        )
    )


def estado_vigencia(chunk: dict, fecha: str) -> str:
    if not str(chunk.get("document_type", "")).startswith("norma"):
        return "no_aplica"
    inicio, fin = chunk.get("validity_start"), chunk.get("validity_end")
    if not inicio or not fin:
        return "desconocida"
    return (
        "vigente_en_fecha" if inicio <= fecha <= fin else "fuera_de_vigencia_en_fecha"
    )
