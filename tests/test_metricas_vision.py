from pathlib import Path

import pytest
import yaml

from src.vision.metricas import evaluar_clasificacion, resumir_riesgos


def test_evaluacion_reporta_metricas_matriz_y_riesgos_sin_umbral():
    reales = ["pota", "pota", "concha_de_abanico", "no_identificable"]
    predichas = ["pota", "concha_de_abanico", "concha_de_abanico", "pota"]
    etiquetas = ["pota", "concha_de_abanico", "no_identificable"]

    resultado = evaluar_clasificacion(reales, predichas, etiquetas=etiquetas)

    assert resultado["n_imagenes"] == 4
    assert resultado["macro_f1"] == pytest.approx(7 / 18)
    assert resultado["recall_por_clase"] == {
        "pota": pytest.approx(0.5),
        "concha_de_abanico": pytest.approx(1.0),
        "no_identificable": pytest.approx(0.0),
    }
    assert resultado["matriz_confusion"]["valores"] == [[1, 1, 0], [0, 1, 0], [1, 0, 0]]
    assert resultado["riesgos"] == {
        "entrada_fuera_catalogo_aceptada_como_especie": 1,
        "especie_equivocada_aceptada": 1,
        "ejemplar_identificable_rechazado": 0,
        "imagen_dificil_rechazada_correctamente": 0,
    }


def test_rechaza_etiquetas_desconocidas_y_longitudes_distintas():
    with pytest.raises(ValueError, match="igual longitud"):
        evaluar_clasificacion(["pota"], [])
    with pytest.raises(ValueError, match="fuera del catálogo"):
        resumir_riesgos(["pota"], ["especie_inventada"])


def test_criterios_conservan_umbral_pendiente_y_casos_de_riesgo():
    raiz = Path(__file__).resolve().parents[1]
    criterios = yaml.safe_load(
        (raiz / "configs" / "criterios_vision.yaml").read_text(encoding="utf-8")
    )

    assert criterios["estado"] == "borrador_pendiente_especialista"
    assert criterios["metricas"]["primaria"] == "macro_f1"
    assert criterios["umbrales"] == {
        "macro_f1_minimo": None,
        "recall_minimo_por_clase": None,
        "cobertura_rechazo_minima": None,
        "riesgo_maximo": None,
        "aprobacion_especialista": "pendiente",
    }
    assert {caso["severidad"] for caso in criterios["costos_ordinales"]} == {
        "alta",
        "media",
        "baja",
    }
