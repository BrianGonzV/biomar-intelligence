import pandas as pd
import pytest

from src.ml.features import crear_variables_temporales


@pytest.fixture
def datos_prueba():
    registros = []

    for especie in ("POTA", "CONCHA DE ABANICO", "MERLUZA"):
        for mes in range(1, 16):
            registros.append(
                {
                    "especie": especie,
                    "anio": 2022 if mes <= 12 else 2023,
                    "mes": mes if mes <= 12 else mes - 12,
                    "toneladas": float(mes * 100),
                }
            )

    return pd.DataFrame(registros)


def test_genera_registros_por_especie(datos_prueba):
    resultado = crear_variables_temporales(datos_prueba)

    assert len(resultado) == 45
    assert resultado.groupby("especie").size().eq(15).all()


def test_calcula_rezagos_correctamente(datos_prueba):
    resultado = crear_variables_temporales(datos_prueba)

    pota = resultado[resultado["especie"] == "POTA"]
    febrero = pota[pota["fecha"] == "2022-02-01"].iloc[0]

    assert febrero["lag_1"] == 100.0


def test_media_movil_usa_solo_meses_anteriores(datos_prueba):
    resultado = crear_variables_temporales(datos_prueba)

    pota = resultado[resultado["especie"] == "POTA"]
    abril = pota[pota["fecha"] == "2022-04-01"].iloc[0]

    assert abril["media_movil_3"] == pytest.approx(200.0)


def test_cambiar_valor_del_mes_objetivo_no_altera_sus_features(
    datos_prueba,
):
    original = crear_variables_temporales(datos_prueba)

    modificados = datos_prueba.copy()
    modificados.loc[
        (modificados["especie"] == "POTA")
        & (modificados["anio"] == 2022)
        & (modificados["mes"] == 5),
        "toneladas",
    ] = 999999.0

    nuevo = crear_variables_temporales(modificados)

    fecha_objetivo = pd.Timestamp("2022-05-01")

    fila_original = original[
        (original["especie"] == "POTA")
        & (original["fecha"] == fecha_objetivo)
    ]

    fila_nueva = nuevo[
        (nuevo["especie"] == "POTA")
        & (nuevo["fecha"] == fecha_objetivo)
    ]

    columnas = [
        "lag_1",
        "lag_2",
        "lag_3",
        "lag_6",
        "lag_12",
        "media_movil_3",
        "media_movil_6",
    ]

    pd.testing.assert_frame_equal(
        fila_original[columnas].reset_index(drop=True),
        fila_nueva[columnas].reset_index(drop=True),
    )


def test_mes_futuro_no_altera_features_del_mes_anterior(datos_prueba):
    original = crear_variables_temporales(datos_prueba)

    modificados = datos_prueba.copy()
    modificados.loc[
        (modificados["especie"] == "POTA")
        & (modificados["anio"] == 2022)
        & (modificados["mes"] == 6),
        "toneladas",
    ] = 999999.0

    nuevo = crear_variables_temporales(modificados)

    fecha_objetivo = pd.Timestamp("2022-05-01")

    columnas = [
        "lag_1",
        "lag_2",
        "lag_3",
        "lag_6",
        "lag_12",
        "media_movil_3",
        "media_movil_6",
    ]

    fila_original = original[
        (original["especie"] == "POTA")
        & (original["fecha"] == fecha_objetivo)
    ]

    fila_nueva = nuevo[
        (nuevo["especie"] == "POTA")
        & (nuevo["fecha"] == fecha_objetivo)
    ]

    pd.testing.assert_frame_equal(
        fila_original[columnas].reset_index(drop=True),
        fila_nueva[columnas].reset_index(drop=True),
    )


def test_mes_ausente_no_se_convierte_en_cero(datos_prueba):
    datos = datos_prueba[
        ~(
            (datos_prueba["especie"] == "POTA")
            & (datos_prueba["anio"] == 2022)
            & (datos_prueba["mes"] == 5)
        )
    ]

    resultado = crear_variables_temporales(datos)

    pota = resultado[resultado["especie"] == "POTA"]
    mayo = pota[pota["fecha"] == "2022-05-01"].iloc[0]

    assert pd.isna(mayo["toneladas"])
