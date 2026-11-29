"""Contrato de metadatos públicos para imágenes del piloto de visión."""

from collections import Counter
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Literal

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator

RAIZ = Path(__file__).resolve().parents[2]
RUTA_CATALOGO = RAIZ / "configs" / "clases.yaml"

EstadoEtiqueta = Literal["pendiente", "verificada", "no_identificable"]
EstadoDataset = Literal["pendiente", "aprobada", "retenida", "excluida"]
Angulo = Literal["lateral", "dorsal", "cabeza_aleta", "otra", "desconocido"]
Luz = Literal["natural", "artificial", "mixta", "desconocida"]
Fondo = Literal["caleta", "mercado", "terminal", "estudio", "otro", "desconocido"]
Calidad = Literal["alta", "media", "baja", "no_evaluable"]
Origen = Literal["captura_propia", "inaturalist", "gbif", "commons", "fishbase", "otro"]
Dificultad = Literal[
    "ninguna",
    "borrosa",
    "vista_parcial",
    "occlusion",
    "multiples_especies",
    "fuera_del_catalogo",
    "otra",
]


def cargar_catalogo(ruta: Path | None = None) -> set[str]:
    """Devuelve IDs del catálogo de visión, aunque todavía sea un borrador."""
    contenido = yaml.safe_load((ruta or RUTA_CATALOGO).read_text(encoding="utf-8"))
    clases = contenido.get("clases", []) if isinstance(contenido, dict) else []
    ids = {clase.get("id") for clase in clases if isinstance(clase, dict)}
    if not ids or not all(isinstance(valor, str) and valor for valor in ids):
        raise ValueError("El catálogo debe declarar IDs de clase no vacíos.")
    return ids


class MetadataImagen(BaseModel):
    """Metadatos compartibles; no incluye nombres, contactos ni coordenadas precisas."""

    imagen_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$")
    archivo: str
    sesion_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$")
    ejemplar_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$")
    fecha_captura: date
    especie_propuesta: str | None = None
    estado_etiqueta: EstadoEtiqueta
    angulo: Angulo
    luz: Luz
    fondo: Fondo
    escala_presente: bool
    calidad: Calidad
    dificultades: frozenset[Dificultad] = frozenset({"ninguna"})
    origen: Origen
    referencia_origen: str | None = None
    autor_fuente: str | None = Field(default=None, max_length=300)
    referencia_derechos: str | None = None
    autorizacion_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{3,64}$")
    exif_revisado: bool
    datos_sensibles_detectados: bool
    estado_dataset: EstadoDataset
    observaciones: str = Field(max_length=1000)

    @field_validator("archivo")
    @classmethod
    def validar_archivo(cls, valor: str) -> str:
        ruta = PurePosixPath(valor)
        permitidos = {".jpg", ".jpeg", ".png", ".webp"}
        if (
            ruta.is_absolute()
            or ".." in ruta.parts
            or len(ruta.parts) < 2
            or ruta.parts[0] != "imagenes"
            or ruta.suffix.lower() not in permitidos
            or any(not parte.replace("_", "").replace("-", "").replace(".", "").isalnum()
                   for parte in ruta.parts)
        ):
            raise ValueError("archivo debe ser una ruta relativa segura dentro de imagenes/.")
        return ruta.as_posix()

    @field_validator("referencia_origen", "referencia_derechos")
    @classmethod
    def validar_url_referencia(cls, valor: str | None) -> str | None:
        if valor is not None and not valor.startswith("https://"):
            raise ValueError("Las referencias deben ser HTTPS cuando se indiquen.")
        return valor

    @field_validator("dificultades")
    @classmethod
    def validar_dificultades(cls, valores: frozenset[Dificultad]) -> frozenset[Dificultad]:
        if not valores:
            raise ValueError("dificultades debe declarar ninguna o al menos una dificultad.")
        if "ninguna" in valores and len(valores) > 1:
            raise ValueError("ninguna no puede combinarse con otra dificultad.")
        return valores

    @model_validator(mode="after")
    def validar_estado(self):
        if self.estado_etiqueta == "no_identificable" and self.especie_propuesta:
            raise ValueError("no_identificable no puede proponer una especie.")
        if self.estado_etiqueta != "no_identificable" and not self.especie_propuesta:
            raise ValueError("La etiqueta pendiente o verificada requiere especie_propuesta.")
        if self.origen == "captura_propia" and not self.autorizacion_id:
            raise ValueError("La captura propia requiere un código de autorización.")
        if self.origen != "captura_propia" and (
            not self.referencia_origen
            or not self.autor_fuente
            or not self.referencia_derechos
        ):
            raise ValueError(
                "La fuente externa requiere origen, autor y derechos documentados."
            )
        if self.datos_sensibles_detectados and self.estado_dataset == "aprobada":
            raise ValueError("Una imagen con datos sensibles no puede aprobarse.")
        if self.estado_dataset == "aprobada" and (
            self.estado_etiqueta != "verificada" or not self.exif_revisado
        ):
            raise ValueError("Una imagen aprobada exige etiqueta verificada y EXIF revisado.")
        return self


def validar_registros(
    registros: list[dict], *, clases_validas: set[str] | None = None
) -> list[MetadataImagen]:
    """Valida filas y evita identificadores o rutas duplicados."""
    if not isinstance(registros, list):
        raise TypeError("registros debe ser una lista.")
    clases_validas = clases_validas or cargar_catalogo()
    salida = [MetadataImagen.model_validate(registro) for registro in registros]
    for campo in ("imagen_id", "archivo"):
        valores = [getattr(registro, campo) for registro in salida]
        if len(valores) != len(set(valores)):
            raise ValueError(f"{campo} no puede repetirse.")
    for registro in salida:
        if (
            registro.especie_propuesta
            and registro.especie_propuesta not in clases_validas
        ):
            raise ValueError("especie_propuesta no pertenece al catálogo actual.")
    return salida


def resumen_metadatos(registros: list[dict]) -> dict:
    """Resume registros validados sin calcular resultados de un dataset inexistente."""
    validados = validar_registros(registros)
    return {
        "filas": len(validados),
        "por_estado_dataset": dict(
            sorted(Counter(registro.estado_dataset for registro in validados).items())
        ),
        "por_estado_etiqueta": dict(
            sorted(Counter(registro.estado_etiqueta for registro in validados).items())
        ),
        "por_origen": dict(
            sorted(Counter(registro.origen for registro in validados).items())
        ),
    }
