"""Preprocesamiento y selección temporal de candidatos."""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.ml.baseline import predecir_baseline
from src.ml.features import COLUMNAS_FEATURES, VARIABLES_EXTERNAS

SEMILLA = 42
NUMERICAS = COLUMNAS_FEATURES[1:] + VARIABLES_EXTERNAS[:1]
PREDICTORAS = ["especie", *NUMERICAS, "bandera_veda"]


def predecir(modelo, datos):
    if isinstance(modelo, dict):
        return predecir_baseline(modelo, datos).prediccion.to_numpy()
    return modelo.predict(datos[PREDICTORAS]).clip(min=0)


def intervalos(cuantiles, datos, punto):
    limites = {q: predecir(modelo, datos) for q, modelo in cuantiles.items()}
    bajo80 = np.minimum(limites[0.10], punto)
    alto80 = np.maximum(limites[0.90], punto)
    return {
        80: (bajo80, alto80),
        90: (np.minimum(limites[0.05], bajo80), np.maximum(limites[0.95], alto80)),
    }


def dividir(datos, config):
    particiones = {}
    fin_anterior = None
    for nombre in ("entrenamiento", "validacion", "test"):
        inicio = pd.Timestamp(config[nombre]["inicio"])
        fin = pd.Timestamp(config[nombre]["fin"])
        if inicio > fin or (fin_anterior is not None and inicio <= fin_anterior):
            raise ValueError("Los rangos deben estar ordenados y no superponerse.")
        particiones[nombre] = datos.loc[datos.fecha.between(inicio, fin)].copy()
        if particiones[nombre].empty:
            raise ValueError(f"Partición vacía: {nombre}")
        fin_anterior = fin
    return particiones


def ventanas_temporales(datos, *, n_splits, meses_validacion, gap_meses):
    """Divide meses de calendario completos, incluso cuando falten observaciones."""
    meses = pd.date_range(datos.fecha.min(), datos.fecha.max(), freq="MS")
    cv = TimeSeriesSplit(n_splits=n_splits, test_size=meses_validacion, gap=gap_meses)
    for i, j in cv.split(meses):
        yield (
            np.flatnonzero(datos.fecha.isin(meses[i])),
            np.flatnonzero(datos.fecha.isin(meses[j])),
        )


def crear_pipeline(candidato, parametros=None):
    transformador = ColumnTransformer(
        [
            (
                "especie",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                ["especie"],
            ),
            (
                "numericas",
                make_pipeline(
                    SimpleImputer(strategy="median", keep_empty_features=True),
                    StandardScaler(),
                ),
                NUMERICAS,
            ),
            # -1 identifica un estado regulatorio desconocido.
            (
                "veda",
                SimpleImputer(strategy="constant", fill_value=-1),
                ["bandera_veda"],
            ),
        ],
        verbose_feature_names_out=False,
    )
    clases = {"RF": RandomForestRegressor, "GBR": GradientBoostingRegressor}
    return make_pipeline(
        transformador, clases[candidato](random_state=SEMILLA, **(parametros or {}))
    )
