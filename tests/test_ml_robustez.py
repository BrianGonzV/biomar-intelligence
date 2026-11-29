import itertools
import json

import numpy as np
import pandas as pd
import pytest
from pydantic import ValidationError

from src.ml.features import incorporar_variables_externas
from src.ml.pipelines import ventanas_temporales
from src.ml.pronostico import RAIZ, RUTA_MODELO, pronosticar_desembarque


def test_ventanas_agrupan_especies_y_respetan_gap():
    split = json.loads((RAIZ / "data/splits/ml_split.json").read_text(encoding="utf-8"))
    meses = pd.date_range("2022-01", "2025-01", freq="MS")
    datos = pd.DataFrame({"fecha": meses.repeat(3)})
    ventanas = list(ventanas_temporales(datos, **split["cv"]))
    for i, j in ventanas:
        ajuste, validacion = datos.iloc[i], datos.iloc[j]
        assert ajuste.fecha.max() + pd.offsets.MonthBegin(2) == validacion.fecha.min()
        assert validacion.fecha.nunique() == 4
        assert validacion.groupby("fecha").size().eq(3).all()
        assert validacion.fecha.max() <= pd.Timestamp(split["entrenamiento"]["fin"])
    assert all(set(a).issubset(b) for (a, _), (b, _) in itertools.pairwise(ventanas))


def test_variables_externas_respetan_publicacion_y_rezago():
    datos = pd.DataFrame(
        {"fecha": pd.date_range("2025-02", "2025-04", freq="MS"), "especie": "MERLUZA"}
    )
    clima = pd.DataFrame(
        {
            "fecha": ["2024-12-01", "2025-01-01", "2025-02-01", "2025-03-01"],
            "anomalia_nino12": [0.2, 0.4, 0.6, 99],
        }
    )
    vedas = pd.DataFrame(
        {
            "especie": ["MERLUZA"],
            "publicacion": ["2025-02-20"],
            "inicio": ["2025-02-21"],
            "fin": ["2025-03-22"],
        }
    )
    variables = incorporar_variables_externas(datos, clima, vedas)
    assert variables.anomalia_nino12_lag2.tolist() == [0.2, 0.4, 0.6]
    assert variables.bandera_veda.notna().tolist() == [False, True, False]


def test_modelo_ausente_y_especie_sin_historial(tmp_path):
    assert (
        pronosticar_desembarque(
            "POTA", "2025-10", ruta_modelo=tmp_path / "ausente"
        ).estado
        == "modelo_no_cargado"
    )
    assert pronosticar_desembarque("ANCHOVETA", "2025-10").estado == "sin_historial"


@pytest.mark.parametrize(
    "especie,mes", [("POTA", "2025-13"), ("", "2025-01"), (None, "2025-01")]
)
def test_solicitud_invalida(especie, mes):
    with pytest.raises(ValidationError):
        pronosticar_desembarque(especie, mes)


@pytest.fixture
def historia():
    if not RUTA_MODELO.is_file():
        pytest.skip("Genera el artefacto mediante src.ml.entrenar.")
    meses = pd.date_range("2024-01", "2026-07", freq="MS")
    return pd.DataFrame(
        {
            "especie": "POTA",
            "puerto": "DPA PAITA",
            "anio": meses.year,
            "mes": meses.month,
            "toneladas": 2_000.0,
        }
    )


def test_estimacion_distingue_la_referencia_del_puerto(historia):
    resultado = pronosticar_desembarque("pota", "2025-10", "DPA PAITA", datos=historia)
    assert resultado.estado == "estimado"
    assert resultado.referencia_puerto.promedio == 2_000
    assert resultado.ubicacion == "Piura regional"
    assert resultado.intervalo_90[0] <= resultado.intervalo_80[0] <= resultado.valor
    assert resultado.valor <= resultado.intervalo_80[1] <= resultado.intervalo_90[1]


def test_historia_incompleta_y_rango(historia):
    historia.loc[historia.anio.eq(2025) & historia.mes.eq(9), "toneladas"] = np.nan
    assert (
        pronosticar_desembarque("POTA", "2025-10", datos=historia).estado
        == "sin_historial"
    )
    assert (
        pronosticar_desembarque("POTA", "2027-01", datos=historia).estado
        == "fuera_de_rango"
    )
    assert (
        pronosticar_desembarque(
            "POTA", "2025-11", datos=historia, anomalia_escenario=200
        ).estado
        == "fuera_de_rango"
    )


def test_outlier_con_aviso(historia):
    historia.loc[historia.anio.eq(2025) & historia.mes.eq(9), "toneladas"] = 1e7
    pronostico = pronosticar_desembarque("POTA", "2025-10", datos=historia)
    assert any("supera el máximo" in aviso for aviso in pronostico.advertencias)
