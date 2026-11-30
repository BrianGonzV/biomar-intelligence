"""Controles explícitos; no sustituyen validación humana ni seguridad completa."""

import re

INJECTION = re.compile(
    r"(?i)(ignore (all )?(previous|prior) instructions|ignora (todas )?las instrucciones|reveal (the )?system prompt|revela el prompt del sistema|act as system)"
)
DOMINIO = re.compile(
    r"(?i)\b(pesca|pesqu|especie|desembarque|biomar|veda|merluza|pota|calamar|anchoveta|IMARPE|PRODUCE)\b"
)
DECISION_ADMINISTRATIVA = re.compile(
    r"(?i)\b(sancion|infraccion|infractor|legalidad|es legal|cumple la norma|autorizar pesca|permiso de pesca)\b"
)


def detectar_inyeccion(texto: str) -> bool:
    return bool(INJECTION.search(texto))


def consulta_en_dominio(texto: str) -> bool:
    return bool(DOMINIO.search(texto))


def requiere_autoridad_humana(texto: str) -> bool:
    return bool(DECISION_ADMINISTRATIVA.search(texto))


def estado_vigencia(chunk: dict, fecha: str) -> str:
    if not str(chunk.get("document_type", "")).startswith("norma"):
        return "no_aplica"
    inicio, fin = chunk.get("validity_start"), chunk.get("validity_end")
    if not inicio or not fin:
        return "desconocida"
    return (
        "vigente_en_fecha" if inicio <= fecha <= fin else "fuera_de_vigencia_en_fecha"
    )
