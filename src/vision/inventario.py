"""Validación y resumen de fichas públicas candidatas, sin descargar imágenes."""

import json
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parents[2]
INVENTARIO = RAIZ / "data/inventario_imagenes.json"
ESTADOS = {"candidata", "retenida", "aprobada", "excluida"}
REVISIONES = {"pendiente", "verificada", "conflicto"}
CAMPOS = {
    "id", "url_ficha", "autor", "licencia", "url_licencia", "fecha_consulta",
    "taxon_fuente", "vista", "estado", "motivo", "revision_taxonomica",
    "revision_derechos", "revisor", "alcance_aprobado",
}
OPCIONALES = {"revisor", "alcance_aprobado"}


def validar_fichas(fichas: list[dict]) -> None:
    """Rechaza fichas incompletas y aprobaciones sin revisión documentada."""
    if not isinstance(fichas, list):
        raise TypeError("El inventario debe ser una lista de fichas.")
    ids = set()
    for ficha in fichas:
        if not isinstance(ficha, dict) or not CAMPOS.issubset(ficha):
            raise ValueError("Cada ficha debe incluir todos los campos requeridos.")
        if any(not isinstance(ficha[k], str) for k in CAMPOS):
            raise ValueError("Los campos de cada ficha deben ser textos.")
        if any(not ficha[k].strip() for k in CAMPOS - OPCIONALES):
            raise ValueError("Los campos obligatorios no pueden estar vacíos.")
        if ficha["id"] in ids:
            raise ValueError(f"ID duplicado: {ficha['id']}.")
        ids.add(ficha["id"])
        for campo in ("url_ficha", "url_licencia"):
            url = urlparse(ficha[campo])
            if url.scheme != "https" or not url.netloc:
                raise ValueError(f"{campo} debe ser una URL HTTPS válida.")
        try:
            date.fromisoformat(ficha["fecha_consulta"])
        except ValueError as error:
            raise ValueError("La fecha de consulta debe ser AAAA-MM-DD.") from error
        if ficha["estado"] not in ESTADOS or any(
            ficha[k] not in REVISIONES for k in ("revision_taxonomica", "revision_derechos")
        ):
            raise ValueError("Estado o revisión no reconocidos.")
        if ficha["estado"] == "aprobada" and (
            ficha["revision_taxonomica"] != "verificada"
            or ficha["revision_derechos"] != "verificada"
            or not ficha["revisor"].strip()
            or not ficha["alcance_aprobado"].strip()
        ):
            raise ValueError("Una ficha aprobada requiere revisiones, revisor y alcance.")


def resumir_fichas(fichas: list[dict]) -> dict:
    """Cuenta fichas por estado, taxón de la fuente y tipo de vista."""
    validar_fichas(fichas)
    return {
        "total_fichas": len(fichas),
        **{
            nombre: dict(sorted(Counter(f[campo] for f in fichas).items()))
            for nombre, campo in (
                ("por_estado", "estado"),
                ("por_taxon_fuente", "taxon_fuente"),
                ("por_vista", "vista"),
            )
        },
    }


if __name__ == "__main__":
    fichas = json.loads(INVENTARIO.read_text(encoding="utf-8"))
    print(json.dumps(resumir_fichas(fichas), ensure_ascii=False, indent=2))
