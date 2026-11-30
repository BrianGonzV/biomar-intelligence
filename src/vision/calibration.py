"""Calibración de probabilidades y métricas de rechazo de clasificación."""

from __future__ import annotations

from itertools import pairwise

import numpy as np
from scipy.optimize import minimize_scalar


def softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    logits = np.asarray(logits, dtype=np.float64)
    if logits.ndim != 2 or logits.shape[1] < 2:
        raise ValueError("logits debe ser una matriz N x C con C >= 2.")
    if not np.isfinite(logits).all() or temperature <= 0:
        raise ValueError("logits debe ser finito y temperature positiva.")
    z = logits / temperature
    z = z - z.max(axis=1, keepdims=True)
    p = np.exp(z)
    return p / p.sum(axis=1, keepdims=True)


def ajustar_temperature(logits: np.ndarray, etiquetas: np.ndarray) -> dict:
    """Ajusta T en validación minimizando NLL; no usar sobre el test final."""
    logits = np.asarray(logits, dtype=np.float64)
    y = np.asarray(etiquetas, dtype=np.int64)
    if logits.ndim != 2 or len(logits) != len(y) or len(y) == 0:
        raise ValueError("Se requieren logits N x C y una etiqueta por fila.")
    if (y < 0).any() or (y >= logits.shape[1]).any():
        raise ValueError("Hay etiquetas fuera del rango de clases.")

    def nll(log_t):
        p = softmax(logits, float(np.exp(log_t)))
        return float(-np.log(np.clip(p[np.arange(len(y)), y], 1e-12, 1)).mean())

    optimizacion = minimize_scalar(nll, bounds=(-4, 4), method="bounded")
    return {
        "temperature": float(np.exp(optimizacion.x)),
        "nll_antes": nll(0.0),
        "nll_despues": float(optimizacion.fun),
        "n_validacion": len(y),
        "metodo": "temperature scaling escalar sobre logits de validación",
    }


def error_calibracion_esperado(
    probabilidades: np.ndarray, etiquetas: np.ndarray, bins: int = 10
) -> float:
    p = np.asarray(probabilidades, dtype=np.float64)
    y = np.asarray(etiquetas, dtype=np.int64)
    if p.ndim != 2 or len(p) != len(y) or bins < 1 or len(y) == 0:
        raise ValueError("Entradas inválidas para calcular ECE.")
    confianza = p.max(axis=1)
    acierto = p.argmax(axis=1) == y
    bordes = np.linspace(0, 1, bins + 1)
    ece = 0.0
    for i, (izq, der) in enumerate(pairwise(bordes)):
        mascara = (confianza >= izq) & (
            confianza <= der if i == bins - 1 else confianza < der
        )
        if mascara.any():
            ece += mascara.mean() * abs(
                acierto[mascara].mean() - confianza[mascara].mean()
            )
    return float(ece)


def bins_fiabilidad(
    probabilidades: np.ndarray, etiquetas: np.ndarray, bins: int = 10
) -> list[dict]:
    """Resumen para un diagrama de fiabilidad: confianza media y acierto observado."""
    p = np.asarray(probabilidades, dtype=np.float64)
    y = np.asarray(etiquetas, dtype=np.int64)
    if p.ndim != 2 or len(p) != len(y) or bins < 1:
        raise ValueError("Entradas inválidas para diagrama de fiabilidad.")
    confianza, acierto = p.max(axis=1), p.argmax(axis=1) == y
    bordes = np.linspace(0, 1, bins + 1)
    filas = []
    for i, (izq, der) in enumerate(pairwise(bordes)):
        mascara = (confianza >= izq) & (
            confianza <= der if i == bins - 1 else confianza < der
        )
        if mascara.any():
            filas.append(
                {
                    "bin_inicio": float(izq),
                    "bin_fin": float(der),
                    "n": int(mascara.sum()),
                    "confianza_media": float(confianza[mascara].mean()),
                    "accuracy": float(acierto[mascara].mean()),
                }
            )
    return filas


def curva_cobertura_riesgo(
    probabilidades: np.ndarray,
    etiquetas: np.ndarray,
    umbrales: list[float] | None = None,
) -> list[dict]:
    p = np.asarray(probabilidades, dtype=np.float64)
    y = np.asarray(etiquetas, dtype=np.int64)
    if p.ndim != 2 or len(p) != len(y) or len(y) == 0:
        raise ValueError("Entradas inválidas para cobertura-riesgo.")
    umbrales = umbrales or list(np.linspace(0, 1, 21))
    confianza, pred = p.max(axis=1), p.argmax(axis=1)
    filas = []
    for umbral in umbrales:
        aceptada = confianza >= umbral
        filas.append(
            {
                "umbral": float(umbral),
                "cobertura": float(aceptada.mean()),
                "riesgo_error": float((pred[aceptada] != y[aceptada]).mean())
                if aceptada.any()
                else None,
                "n_aceptadas": int(aceptada.sum()),
            }
        )
    return filas


def seleccionar_umbral_por_riesgo(
    probabilidades: np.ndarray,
    etiquetas: np.ndarray,
    *,
    riesgo_maximo: float,
    cobertura_minima: float = 0.0,
) -> dict:
    """Elige en validación la mayor cobertura bajo el riesgo solicitado.

    El umbral se debe estimar con datos de validación representativos. No se
    proporciona un límite de riesgo predeterminado: debe definirse para el uso.
    """
    p = np.asarray(probabilidades, dtype=np.float64)
    y = np.asarray(etiquetas, dtype=np.int64)
    if p.ndim != 2 or len(p) != len(y) or len(y) == 0:
        raise ValueError("Entradas inválidas para seleccionar el umbral.")
    if not np.isfinite(p).all() or (p < 0).any() or not np.allclose(p.sum(1), 1):
        raise ValueError("Las probabilidades deben ser finitas y sumar uno por fila.")
    if (y < 0).any() or (y >= p.shape[1]).any():
        raise ValueError("Hay etiquetas fuera del rango de clases.")
    if not 0 <= riesgo_maximo <= 1 or not 0 <= cobertura_minima <= 1:
        raise ValueError("riesgo_maximo y cobertura_minima deben estar entre 0 y 1.")
    candidatos = curva_cobertura_riesgo(p, y, sorted(set(p.max(1).tolist())))
    elegibles = [
        fila
        for fila in candidatos
        if fila["riesgo_error"] is not None
        and fila["riesgo_error"] <= riesgo_maximo
        and fila["cobertura"] >= cobertura_minima
    ]
    if not elegibles:
        return {
            "umbral": None,
            "riesgo_maximo_solicitado": riesgo_maximo,
            "cobertura_minima_solicitada": cobertura_minima,
            "estado": "sin_umbral_que_cumpla",
            "n_validacion": len(y),
        }
    elegido = max(elegibles, key=lambda fila: (fila["cobertura"], fila["umbral"]))
    return {
        **elegido,
        "riesgo_maximo_solicitado": riesgo_maximo,
        "cobertura_minima_solicitada": cobertura_minima,
        "estado": "seleccionado_en_validacion",
        "n_validacion": len(y),
    }
