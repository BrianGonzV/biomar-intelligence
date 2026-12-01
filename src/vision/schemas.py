"""Contratos Pydantic y validación de metadatos del dataset visual."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MetadataImagen(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    image_id: str = Field(min_length=1, max_length=100)
    file_path: str = Field(min_length=1, max_length=500)
    species_label: str = Field(min_length=1, max_length=100)
    specimen_id: str = Field(min_length=1, max_length=100)
    session_id: str = Field(min_length=1, max_length=100)
    angle: Literal[
        "lateral", "dorsal", "head_detail", "fin_detail", "other", "unknown"
    ]
    lighting: Literal["diffuse", "mixed", "low", "glare", "unknown"]
    source: str = Field(min_length=1, max_length=500)
    license: str = Field(min_length=1, max_length=200)
    consent_status: Literal[
        "granted", "not_required_license_verified", "pending", "restricted"
    ]
    capture_date: date | None
    image_quality: Literal["pending", "evaluable", "noevaluable"]
    quality_note: str | None = Field(default=None, max_length=500)

    @field_validator("image_id", "specimen_id", "session_id")
    @classmethod
    def identificador_opaco(cls, valor: str) -> str:
        if any(char.isspace() for char in valor):
            raise ValueError("Los identificadores no deben contener espacios.")
        return valor

    @field_validator("capture_date", mode="before")
    @classmethod
    def fecha_desconocida(cls, valor):
        return None if valor == "" else valor

    @field_validator("file_path")
    @classmethod
    def ruta_relativa(cls, valor: str) -> str:
        ruta = Path(valor)
        if ruta.is_absolute() or ".." in ruta.parts:
            raise ValueError(
                "file_path debe ser una ruta relativa dentro del proyecto."
            )
        return ruta.as_posix()

    @property
    def autorizada_para_modelado(self) -> bool:
        """Solo permite entrenamiento si calidad y derechos están confirmados."""
        return (
            self.image_quality == "evaluable"
            and self.consent_status in {"granted", "not_required_license_verified"}
            and self.license.lower()
            not in {"unknown", "desconocida", "pending", "pendiente"}
            and self.species_label != "PENDIENTE_REVISION"
            and self.source.lower() not in {"pending", "pendiente", "pendiente_documentacion"}
            and not self.specimen_id.lower().startswith(("pending", "pendiente"))
            and not self.session_id.lower().startswith(("pending", "pendiente"))
            and self.capture_date is not None
        )


class ElementoTopK(BaseModel):
    especie: str
    probabilidad: float = Field(ge=0, le=1)


class ResultadoIdentificacion(BaseModel):
    """Respuesta estable; los errores técnicos no se representan como aciertos."""

    especie: str | None = None
    confianza_calibrada: float | None = Field(default=None, ge=0, le=1)
    top_k: list[ElementoTopK] = Field(default_factory=list)
    estado: Literal[
        "ok", "noevaluable", "fuerade_catalogo", "modelo_no_cargado", "error_inferencia"
    ]
    gradcam: dict | None = None
    model_id: str | None = None
    image_sha256: str | None = None
    advertencias: list[str] = Field(default_factory=list)
