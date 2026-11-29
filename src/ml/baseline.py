"""Baseline estacional para pronostico regional de desembarques."""

import pandas as pd


def ajustar_baseline(
    entrenamiento: pd.DataFrame,
) -> dict:
    """Calcula promedios estacionales usando exclusivamente entrenamiento."""

    requeridas = {"especie", "fecha", "toneladas"}
    faltantes = requeridas - set(entrenamiento.columns)

    if faltantes:
        raise ValueError(f"Faltan columnas requeridas: {sorted(faltantes)}")

    datos = entrenamiento.copy()
    datos["fecha"] = pd.to_datetime(datos["fecha"])

    if datos["toneladas"].isna().any():
        raise ValueError("El entrenamiento contiene objetivos nulos.")

    if datos.duplicated(["especie", "fecha"]).any():
        raise ValueError("Hay registros duplicados por especie y fecha.")

    datos["mes"] = datos["fecha"].dt.month

    promedio_general = datos.groupby("especie")["toneladas"].mean().to_dict()

    promedio_estacional = (
        datos.groupby(["especie", "mes"])["toneladas"].mean().to_dict()
    )

    return {
        "promedio_general": promedio_general,
        "promedio_estacional": promedio_estacional,
    }


def predecir_baseline(
    modelo: dict,
    datos: pd.DataFrame,
) -> pd.DataFrame:
    """Genera predicciones estacionales con respaldo por especie."""

    requeridas = {"especie", "fecha"}
    faltantes = requeridas - set(datos.columns)

    if faltantes:
        raise ValueError(f"Faltan columnas requeridas: {sorted(faltantes)}")

    resultado = datos[["especie", "fecha"]].copy()
    resultado["fecha"] = pd.to_datetime(resultado["fecha"])
    resultado["mes"] = resultado["fecha"].dt.month

    resultado["prediccion"] = [
        modelo["promedio_estacional"].get(
            (especie, mes),
            modelo["promedio_general"].get(especie),
        )
        for especie, mes in zip(
            resultado["especie"],
            resultado["mes"],
        )
    ]

    if resultado["prediccion"].isna().any():
        raise ValueError("No existe historial para respaldar alguna prediccion.")

    resultado["tipo_baseline"] = [
        "estacional"
        if (especie, mes) in modelo["promedio_estacional"]
        else "promedio_general"
        for especie, mes in zip(
            resultado["especie"],
            resultado["mes"],
        )
    ]

    return resultado.drop(columns="mes")
