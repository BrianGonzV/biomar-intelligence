"""Cliente LLM opcional configurable por variables de entorno, sin secretos en código."""

from __future__ import annotations

import os


class LLMUnavailableError(RuntimeError):
<<<<<<< HEAD
    """Error de configuración o conectividad del proveedor LLM."""
=======
    """El proveedor LLM no está configurado o no puede atender la solicitud."""
>>>>>>> c0ace0b (etapa 4)


def create_chat_model():
    provider = os.getenv("BIOMAR_LLM_PROVIDER", "").strip().lower()
    model = os.getenv("BIOMAR_LLM_MODEL", "").strip()
    if not provider or not model:
        raise LLMUnavailableError(
            "Configura BIOMAR_LLM_PROVIDER y BIOMAR_LLM_MODEL."
        )
    temperature = float(os.getenv("BIOMAR_LLM_TEMPERATURE", "0"))
    try:
        if provider == "openai":
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(
                model=model, temperature=temperature, timeout=45, max_retries=2
            )
        if provider == "ollama":
            from langchain_ollama import ChatOllama

            return ChatOllama(model=model, temperature=temperature, num_predict=1024)
    except ImportError as exc:
        raise LLMUnavailableError(
            f"Instala el adaptador opcional del proveedor {provider}."
        ) from exc
    raise ValueError("Proveedor no admitido. Opciones: openai, ollama.")
