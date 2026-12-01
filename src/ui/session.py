"""Helpers para el ciclo de vida de sesiones de demostración."""


def sesion_expirada(
    ultima_actividad: float, ahora: float, limite_segundos: int
) -> bool:
    return ahora - ultima_actividad >= limite_segundos
