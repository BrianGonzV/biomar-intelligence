import pandas as pd
import pytest

from src.ml.baseline import ajustar_baseline, predecir_baseline


@pytest.fixture
def datos_entrenamiento():
    return pd.DataFrame(
        {
            "especie": ["POTA", "POTA", "POTA", "POTA"],
            "fecha": pd.to_datetime(
                [
                    "2022-01-01",
                    "2023-01-01",
                    "2022-02-01",
                    "2023-02-01",
                ]
            ),
            "toneladas": [100.0, 300.0, 200.0, 400.0],
        }
    )


def test_calcula_promedios_estacionales(datos_entrenamiento):
    modelo = ajustar_baseline(datos_entrenamiento)

    assert modelo["promedio_estacional"][("POTA", 1)] == 200.0
    assert modelo["promedio_estacional"][("POTA", 2)] == 300.0


def test_calcula_promedio_general(datos_entrenamiento):
    modelo = ajustar_baseline(datos_entrenamiento)

    assert modelo["promedio_general"]["POTA"] == 250.0


def test_usa_promedio_general_como_respaldo(datos_entrenamiento):
    modelo = ajustar_baseline(datos_entrenamiento)

    futuro = pd.DataFrame(
        {
            "especie": ["POTA"],
            "fecha": pd.to_datetime(["2023-03-01"]),
        }
    )

    resultado = predecir_baseline(modelo, futuro)

    assert resultado.iloc[0]["prediccion"] == 250.0
    assert resultado.iloc[0]["tipo_baseline"] == "promedio_general"


def test_predice_con_promedio_estacional(datos_entrenamiento):
    modelo = ajustar_baseline(datos_entrenamiento)

    futuro = pd.DataFrame(
        {
            "especie": ["POTA"],
            "fecha": pd.to_datetime(["2024-01-01"]),
        }
    )

    resultado = predecir_baseline(modelo, futuro)

    assert resultado.iloc[0]["prediccion"] == 200.0
    assert resultado.iloc[0]["tipo_baseline"] == "estacional"


def test_rechaza_objetivos_nulos(datos_entrenamiento):
    datos = datos_entrenamiento.copy()
    datos.loc[0, "toneladas"] = None

    with pytest.raises(ValueError, match="objetivos nulos"):
        ajustar_baseline(datos)


def test_rechaza_fechas_duplicadas(datos_entrenamiento):
    datos = pd.concat(
        [datos_entrenamiento, datos_entrenamiento.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="duplicados"):
        ajustar_baseline(datos)


def test_rechaza_especie_sin_historial(datos_entrenamiento):
    modelo = ajustar_baseline(datos_entrenamiento)

    futuro = pd.DataFrame(
        {
            "especie": ["MERLUZA"],
            "fecha": pd.to_datetime(["2024-01-01"]),
        }
    )

    with pytest.raises(ValueError, match="No existe historial"):
        predecir_baseline(modelo, futuro)
