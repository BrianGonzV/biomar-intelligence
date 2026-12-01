"""Cliente Gemini configurado desde variables de entorno locales."""

from __future__ import annotations

import math
import os
from typing import Any


class GeminiConfigurationError(RuntimeError):
    """Configuración ausente o inválida para Gemini."""


class GeminiRequestError(RuntimeError):
    """Fallo de red o del proveedor Gemini."""


DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"


def create_chat_model() -> Any:
    from dotenv import load_dotenv
    from langchain_google_genai import ChatGoogleGenerativeAI

    load_dotenv()
    api_key = (
        os.getenv("GOOGLE_API_KEY", "").strip()
        or os.getenv("GEMINI_API_KEY", "").strip()
    )
    if not api_key:
        raise GeminiConfigurationError(
            "Falta GOOGLE_API_KEY o GEMINI_API_KEY. Configúrala localmente en .env; "
            "no la compartas."
        )

    model_name = os.getenv("BIOMAR_LLM_MODEL", DEFAULT_GEMINI_MODEL).strip()
    if not model_name:
        raise GeminiConfigurationError("BIOMAR_LLM_MODEL no puede estar vacío.")
    try:
        temperature = float(os.getenv("BIOMAR_LLM_TEMPERATURE", "0.2"))
    except ValueError as exc:
        raise GeminiConfigurationError(
            "BIOMAR_LLM_TEMPERATURE debe ser numérico."
        ) from exc
    if not math.isfinite(temperature) or not 0 <= temperature <= 2:
        raise GeminiConfigurationError(
            "BIOMAR_LLM_TEMPERATURE debe estar entre 0 y 2."
        )

    return ChatGoogleGenerativeAI(
        model=model_name,
        api_key=api_key,
        temperature=temperature,
        retries=2,
        request_timeout=30,
    )
