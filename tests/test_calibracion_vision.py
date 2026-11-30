import pytest

from src.vision.calibracion import (
    ajustar_temperatura,
    curva_cobertura_riesgo,
    error_calibracion_esperado,
    probabilidades_softmax,
)


def test_softmax_y_temperatura_mejoran_nll_en_ejemplo_sintetico():
    logits = [[6.0, 0.0], [0.0, 6.0], [5.0, 0.0], [0.0, 5.0]]
    reales = [0, 1, 1, 0]

    probabilidades = probabilidades_softmax(logits)
    ajuste = ajustar_temperatura(logits, reales)

    assert all(sum(fila) == pytest.approx(1.0) for fila in probabilidades)
    assert ajuste["nll_despues"] < ajuste["nll_antes"]
    assert ajuste["temperatura"] > 1
    assert ajuste["ece_antes"] >= 0
    assert ajuste["ece_despues"] >= 0


def test_curva_expone_cobertura_y_riesgo_sin_elegir_umbral():
    logits = [[4.0, 0.0], [0.5, 0.0], [1.0, 0.0]]
    reales = [0, 1, 0]

    curva = curva_cobertura_riesgo(logits, reales, umbrales=[0.6, 0.8])

    assert curva[0]["umbral"] == 0.6
    assert curva[0]["cobertura"] == pytest.approx(1.0)
    assert curva[0]["riesgo"] == pytest.approx(1 / 3)
    assert curva[1] == {"umbral": 0.8, "cobertura": pytest.approx(1 / 3), "riesgo": 0.0}


def test_valida_logits_temperatura_bins_y_umbrales():
    with pytest.raises(ValueError, match="igual longitud"):
        ajustar_temperatura([[0.0, 1.0]], [])
    with pytest.raises(ValueError, match="mayor que cero"):
        probabilidades_softmax([[0.0, 1.0]], temperatura=0)
    with pytest.raises(ValueError, match="al menos dos"):
        error_calibracion_esperado([[0.5, 0.5]], [0], bins=1)
    with pytest.raises(ValueError, match="entre 0 y 1"):
        curva_cobertura_riesgo([[0.0, 1.0]], [1], umbrales=[1.1])
