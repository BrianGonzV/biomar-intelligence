"""Contrato seguro de identificación visual, independiente del modelo futuro."""

import warnings
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Literal

from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field, ValidationError

from src.vision.metadatos import cargar_catalogo

MAX_BYTES_PREDETERMINADO = 10 * 1024 * 1024
MAX_PIXELES_PREDETERMINADO = 20_000_000
MIME_POR_EXTENSION = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}
MIME_POR_FORMATO = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}
ETIQUETA_RECHAZO = "no_identificable"


class PrediccionModelo(BaseModel):
    """Respuesta mínima que un predictor real debe entregar al contrato."""

    especie: str | None = None
    confianza: float | None = Field(default=None, ge=0, le=1)


class ResultadoIdentificacion(BaseModel):
    """Resultado seguro para la interfaz, sin exponer contenido de la imagen."""

    estado: Literal[
        "entrada_invalida",
        "imagen_corrupta",
        "modelo_no_cargado",
        "modelo_invalido",
        "rechazada",
        "identificada",
    ]
    mensaje: str
    especie: str | None = None
    confianza: float | None = None
    mime: str | None = None
    ancho: int | None = None
    alto: int | None = None
    version_modelo: str | None = None
    requiere_revision: bool


class _ErrorEntrada(Exception):
    def __init__(self, estado: Literal["entrada_invalida", "imagen_corrupta"], mensaje: str):
        self.estado = estado
        self.mensaje = mensaje
        super().__init__(mensaje)


def _cargar_imagen(
    archivo: Path, *, max_bytes: int, max_pixeles: int
) -> tuple[Image.Image, dict[str, int | str]]:
    if not archivo.is_file():
        raise _ErrorEntrada("entrada_invalida", "El archivo no existe o no es un archivo regular.")
    if archivo.suffix.lower() not in MIME_POR_EXTENSION:
        raise _ErrorEntrada("entrada_invalida", "La extensión del archivo no está permitida.")
    if archivo.stat().st_size > max_bytes:
        raise _ErrorEntrada("entrada_invalida", "El archivo supera el tamaño máximo permitido.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(archivo) as abierta:
                formato = abierta.format
                mime = MIME_POR_FORMATO.get(formato or "")
                if mime is None:
                    raise _ErrorEntrada("entrada_invalida", "El MIME real de la imagen no está permitido.")
                if MIME_POR_EXTENSION[archivo.suffix.lower()] != mime:
                    raise _ErrorEntrada(
                        "entrada_invalida",
                        "La extensión no coincide con el MIME real de la imagen.",
                    )
                ancho, alto = abierta.size
                if ancho * alto > max_pixeles:
                    raise _ErrorEntrada(
                        "entrada_invalida", "La imagen supera la cantidad máxima de píxeles."
                    )
                abierta.load()
                imagen = abierta.convert("RGB").copy()
    except _ErrorEntrada:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise _ErrorEntrada(
            "entrada_invalida", "La imagen supera el límite seguro de descompresión."
        ) from error
    except (OSError, UnidentifiedImageError) as error:
        raise _ErrorEntrada("imagen_corrupta", "No se pudo leer una imagen válida.") from error
    return imagen, {"mime": mime, "ancho": ancho, "alto": alto}


def identificar_especie(
    archivo: Path | str,
    *,
    predictor: Callable[[Image.Image], Mapping[str, object]] | None = None,
    version_modelo: str | None = None,
    umbral_rechazo: float | None = None,
    max_bytes: int = MAX_BYTES_PREDETERMINADO,
    max_pixeles: int = MAX_PIXELES_PREDETERMINADO,
) -> ResultadoIdentificacion:
    """Valida la entrada y delega a un predictor cuando exista uno aprobado."""
    if max_bytes <= 0 or max_pixeles <= 0:
        raise ValueError("Los límites de tamaño y píxeles deben ser positivos.")
    if umbral_rechazo is not None and not 0 <= umbral_rechazo <= 1:
        raise ValueError("umbral_rechazo debe estar entre 0 y 1.")
    try:
        imagen, detalles = _cargar_imagen(
            Path(archivo), max_bytes=max_bytes, max_pixeles=max_pixeles
        )
    except _ErrorEntrada as error:
        return ResultadoIdentificacion(
            estado=error.estado,
            mensaje=error.mensaje,
            requiere_revision=True,
        )

    if predictor is None:
        return ResultadoIdentificacion(
            estado="modelo_no_cargado",
            mensaje="La imagen es válida, pero no hay un modelo de visión cargado.",
            version_modelo=version_modelo,
            requiere_revision=True,
            **detalles,
        )
    try:
        prediccion = PrediccionModelo.model_validate(predictor(imagen))
        permitidas = cargar_catalogo() | {ETIQUETA_RECHAZO}
        if prediccion.especie is not None and prediccion.especie not in permitidas:
            raise ValueError("El predictor devolvió una especie fuera del catálogo.")
        if prediccion.especie is not None and prediccion.confianza is None:
            raise ValueError("Una especie propuesta requiere una confianza entre 0 y 1.")
    except (ValidationError, ValueError, TypeError) as error:
        return ResultadoIdentificacion(
            estado="modelo_invalido",
            mensaje=f"El predictor devolvió una respuesta inválida: {error}",
            version_modelo=version_modelo,
            requiere_revision=True,
            **detalles,
        )

    rechazada = (
        prediccion.especie in {None, ETIQUETA_RECHAZO}
        or (
            umbral_rechazo is not None
            and prediccion.confianza is not None
            and prediccion.confianza < umbral_rechazo
        )
    )
    if rechazada:
        return ResultadoIdentificacion(
            estado="rechazada",
            mensaje="La imagen requiere revisión humana; no se propone una especie.",
            confianza=prediccion.confianza,
            mime=detalles["mime"],
            ancho=detalles["ancho"],
            alto=detalles["alto"],
            version_modelo=version_modelo,
            requiere_revision=True,
        )
    return ResultadoIdentificacion(
        estado="identificada",
        mensaje="Propuesta de clasificación pendiente de validación según el flujo definido.",
        especie=prediccion.especie,
        confianza=prediccion.confianza,
        mime=detalles["mime"],
        ancho=detalles["ancho"],
        alto=detalles["alto"],
        version_modelo=version_modelo,
        requiere_revision=False,
    )
