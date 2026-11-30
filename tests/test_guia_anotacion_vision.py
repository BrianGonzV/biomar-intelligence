from pathlib import Path
from typing import get_args

import yaml

from src.vision.metadatos import Angulo, Calidad, Dificultad, Luz, cargar_catalogo


def test_guia_anotacion_refleja_catalogo_y_contrato_de_metadatos():
    raiz = Path(__file__).resolve().parents[1]
    configuracion = yaml.safe_load(
        (raiz / "configs" / "anotacion_vision.yaml").read_text(encoding="utf-8")
    )
    campos = configuracion["campos"]

    assert configuracion["estado"] == "borrador_pendiente_especialista"
    assert configuracion["proyecto"]["proyecto_creado"] is False
    assert set(campos["taxon"]["opciones"]) == cargar_catalogo() | {"no_identificable"}
    assert set(campos["angulo"]["opciones"]) == set(get_args(Angulo))
    assert set(campos["luz"]["opciones"]) == set(get_args(Luz))
    assert set(campos["calidad"]["opciones"]) == set(get_args(Calidad))
    assert set(campos["dificultades"]["opciones"]) == set(get_args(Dificultad))


def test_guia_preserva_anotacion_independiente_y_privacidad():
    raiz = Path(__file__).resolve().parents[1]
    configuracion = yaml.safe_load(
        (raiz / "configs" / "anotacion_vision.yaml").read_text(encoding="utf-8")
    )

    doble = configuracion["doble_anotacion"]
    assert doble["requerida"] is True
    assert doble["orden"] == "independiente_antes_de_conciliacion"
    assert doble["acuerdo"] == "kappa_cohen_para_taxon"
    assert "anotador_id_pseudonimo" in doble["identificadores"]
    assert configuracion["privacidad"]["excluir_si_detectado"] is True
