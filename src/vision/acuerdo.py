"""Validación y cálculo de acuerdo para dos rondas de anotación de imágenes."""

import csv
from collections.abc import Iterable
from pathlib import Path

from pydantic import BaseModel, Field
from sklearn.metrics import cohen_kappa_score

from src.vision.metadatos import cargar_catalogo

RECHAZO = "no_identificable"
COLUMNAS_REQUERIDAS = {
    "imagen_id",
    "anotador_id_pseudonimo",
    "ronda",
    "taxon",
}


class AnotacionTaxonomica(BaseModel):
    """Fila mínima, seudonimizada y portable entre plataformas."""

    imagen_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$")
    anotador_id_pseudonimo: str = Field(
        pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$"
    )
    ronda: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{1,63}$")
    taxon: str = Field(pattern=r"^[a-z][a-z0-9_]{1,63}$")


def cargar_anotaciones_csv(ruta: Path) -> list[dict[str, str]]:
    """Lee una exportación normalizada, sin asumir un formato propietario."""
    with ruta.open(encoding="utf-8", newline="") as archivo:
        lector = csv.DictReader(archivo)
        encabezados = set(lector.fieldnames or [])
        faltantes = COLUMNAS_REQUERIDAS - encabezados
        if faltantes:
            raise ValueError(
                "Faltan columnas requeridas: " + ", ".join(sorted(faltantes))
            )
        return [dict(fila) for fila in lector]


def _validar_ronda(registros: Iterable[dict]) -> list[AnotacionTaxonomica]:
    anotaciones = [AnotacionTaxonomica.model_validate(registro) for registro in registros]
    if not anotaciones:
        raise ValueError("Cada ronda debe contener al menos una anotación.")

    anotadores = {registro.anotador_id_pseudonimo for registro in anotaciones}
    rondas = {registro.ronda for registro in anotaciones}
    imagenes = [registro.imagen_id for registro in anotaciones]
    clases_validas = cargar_catalogo() | {RECHAZO}

    if len(anotadores) != 1:
        raise ValueError("Una ronda debe pertenecer a un único anotador seudonimizado.")
    if len(rondas) != 1:
        raise ValueError("Una comparación recibe una sola ronda por anotador.")
    if len(imagenes) != len(set(imagenes)):
        raise ValueError("imagen_id no puede repetirse dentro de una ronda.")
    if clases_desconocidas := {registro.taxon for registro in anotaciones} - clases_validas:
        raise ValueError(
            "Hay taxones fuera del catálogo: " + ", ".join(sorted(clases_desconocidas))
        )
    return anotaciones


def calcular_acuerdo_taxonomico(
    ronda_a: Iterable[dict], ronda_b: Iterable[dict]
) -> dict:
    """Calcula κ de Cohen tras comprobar independencia y universo idéntico."""
    a = _validar_ronda(ronda_a)
    b = _validar_ronda(ronda_b)
    if a[0].anotador_id_pseudonimo == b[0].anotador_id_pseudonimo:
        raise ValueError("Las rondas deben pertenecer a anotadores distintos.")

    por_imagen_a = {registro.imagen_id: registro for registro in a}
    por_imagen_b = {registro.imagen_id: registro for registro in b}
    if por_imagen_a.keys() != por_imagen_b.keys():
        raise ValueError("Las rondas deben cubrir exactamente el mismo conjunto de imagen_id.")

    imagenes = sorted(por_imagen_a)
    etiquetas_a = [por_imagen_a[imagen].taxon for imagen in imagenes]
    etiquetas_b = [por_imagen_b[imagen].taxon for imagen in imagenes]
    clases_observadas = set(etiquetas_a) | set(etiquetas_b)
    if len(clases_observadas) < 2:
        raise ValueError("κ no es interpretable con menos de dos clases observadas.")

    discrepancias = [
        {
            "imagen_id": imagen,
            "taxon_anotador_a": por_imagen_a[imagen].taxon,
            "taxon_anotador_b": por_imagen_b[imagen].taxon,
        }
        for imagen in imagenes
        if por_imagen_a[imagen].taxon != por_imagen_b[imagen].taxon
    ]
    coincidencias = len(imagenes) - len(discrepancias)
    return {
        "n_imagenes": len(imagenes),
        "anotador_a": a[0].anotador_id_pseudonimo,
        "anotador_b": b[0].anotador_id_pseudonimo,
        "ronda_a": a[0].ronda,
        "ronda_b": b[0].ronda,
        "clases_observadas": sorted(clases_observadas),
        "acuerdo_observado": coincidencias / len(imagenes),
        "kappa_cohen": float(cohen_kappa_score(etiquetas_a, etiquetas_b)),
        "discrepancias": discrepancias,
    }
