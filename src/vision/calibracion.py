"""Calibración y análisis selectivo para logits de un modelo visual futuro."""

from collections.abc import Sequence
from math import exp, isfinite, log


def _validar_logits(logits: Sequence[Sequence[float]], reales: Sequence[int]) -> int:
    if not logits or len(logits) != len(reales):
        raise ValueError("logits y reales deben tener igual longitud positiva.")
    clases = len(logits[0])
    if clases < 2 or any(len(fila) != clases for fila in logits):
        raise ValueError("logits debe ser una matriz rectangular con al menos dos clases.")
    if not all(isfinite(valor) for fila in logits for valor in fila):
        raise ValueError("logits debe contener solo valores finitos.")
    if any(not isinstance(real, int) or not 0 <= real < clases for real in reales):
        raise ValueError("reales debe contener índices enteros de clase válidos.")
    return clases


def probabilidades_softmax(
    logits: Sequence[Sequence[float]], *, temperatura: float = 1.0
) -> list[list[float]]:
    """Aplica softmax estable con una temperatura positiva."""
    if temperatura <= 0 or not isfinite(temperatura):
        raise ValueError("temperatura debe ser un número finito mayor que cero.")
    if not logits or any(not fila for fila in logits):
        raise ValueError("logits debe contener al menos una fila y una clase.")
    if not all(isfinite(valor) for fila in logits for valor in fila):
        raise ValueError("logits debe contener solo valores finitos.")
    probabilidades = []
    for fila in logits:
        maximo = max(fila)
        exponenciales = [exp((valor - maximo) / temperatura) for valor in fila]
        normalizador = sum(exponenciales)
        probabilidades.append([valor / normalizador for valor in exponenciales])
    return probabilidades


def perdida_logaritmica(
    logits: Sequence[Sequence[float]], reales: Sequence[int], *, temperatura: float = 1.0
) -> float:
    """Calcula NLL media para etiquetas índice y logits ya validados."""
    _validar_logits(logits, reales)
    probabilidades = probabilidades_softmax(logits, temperatura=temperatura)
    return -sum(log(fila[real]) for fila, real in zip(probabilidades, reales, strict=True)) / len(reales)


def error_calibracion_esperado(
    probabilidades: Sequence[Sequence[float]], reales: Sequence[int], *, bins: int = 10
) -> float:
    """Calcula ECE por confianza máxima; requiere interpretación junto con el test."""
    if bins < 2:
        raise ValueError("bins debe ser al menos dos.")
    _validar_logits(probabilidades, reales)
    cubetas = [[] for _ in range(bins)]
    for fila, real in zip(probabilidades, reales, strict=True):
        confianza = max(fila)
        prediccion = fila.index(confianza)
        indice = min(int(confianza * bins), bins - 1)
        cubetas[indice].append((confianza, prediccion == real))
    total = len(reales)
    return sum(
        len(cubeta) / total
        * abs(
            sum(confianza for confianza, _ in cubeta) / len(cubeta)
            - sum(acierto for _, acierto in cubeta) / len(cubeta)
        )
        for cubeta in cubetas
        if cubeta
    )


def ajustar_temperatura(
    logits: Sequence[Sequence[float]],
    reales: Sequence[int],
    *,
    limites: tuple[float, float] = (0.05, 10.0),
    iteraciones: int = 80,
) -> dict:
    """Ajusta una única temperatura minimizando NLL, sin elegir rechazo."""
    _validar_logits(logits, reales)
    minimo, maximo = limites
    if not 0 < minimo < maximo or iteraciones < 1:
        raise ValueError("límites positivos ordenados e iteraciones positivas son obligatorios.")
    proporcion = (5**0.5 - 1) / 2
    izquierda, derecha = minimo, maximo
    punto_a = derecha - proporcion * (derecha - izquierda)
    punto_b = izquierda + proporcion * (derecha - izquierda)
    for _ in range(iteraciones):
        if perdida_logaritmica(logits, reales, temperatura=punto_a) <= perdida_logaritmica(
            logits, reales, temperatura=punto_b
        ):
            derecha = punto_b
            punto_b = punto_a
            punto_a = derecha - proporcion * (derecha - izquierda)
        else:
            izquierda = punto_a
            punto_a = punto_b
            punto_b = izquierda + proporcion * (derecha - izquierda)
    candidatos = [minimo, maximo, punto_a, punto_b]
    temperatura = min(
        candidatos, key=lambda valor: perdida_logaritmica(logits, reales, temperatura=valor)
    )
    antes = probabilidades_softmax(logits)
    despues = probabilidades_softmax(logits, temperatura=temperatura)
    return {
        "temperatura": temperatura,
        "nll_antes": perdida_logaritmica(logits, reales),
        "nll_despues": perdida_logaritmica(logits, reales, temperatura=temperatura),
        "ece_antes": error_calibracion_esperado(antes, reales),
        "ece_despues": error_calibracion_esperado(despues, reales),
    }


def curva_cobertura_riesgo(
    logits: Sequence[Sequence[float]],
    reales: Sequence[int],
    *,
    temperatura: float = 1.0,
    umbrales: Sequence[float],
) -> list[dict]:
    """Resume cobertura y riesgo por umbral, sin seleccionar uno automáticamente."""
    _validar_logits(logits, reales)
    if not umbrales or any(not 0 <= umbral <= 1 for umbral in umbrales):
        raise ValueError("umbrales debe contener al menos un valor entre 0 y 1.")
    probabilidades = probabilidades_softmax(logits, temperatura=temperatura)
    predicciones = [fila.index(max(fila)) for fila in probabilidades]
    confianzas = [max(fila) for fila in probabilidades]
    curva = []
    for umbral in sorted(set(umbrales)):
        seleccionadas = [
            indice for indice, confianza in enumerate(confianzas) if confianza >= umbral
        ]
        cobertura = len(seleccionadas) / len(reales)
        riesgo = (
            None
            if not seleccionadas
            else 1
            - sum(predicciones[indice] == reales[indice] for indice in seleccionadas)
            / len(seleccionadas)
        )
        curva.append({"umbral": umbral, "cobertura": cobertura, "riesgo": riesgo})
    return curva
