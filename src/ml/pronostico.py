"""Contrato de pronóstico mensual regional y referencias por puerto."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

import joblib
import pandas as pd
from pydantic import BaseModel, Field, FiniteFloat

from src.ml.features import (
    ESPECIES_OBJETIVO,
    crear_variables_temporales,
    incorporar_variables_externas,
)
from src.ml.pipelines import PREDICTORAS, intervalos, predecir

RAIZ = Path(__file__).resolve().parents[2]
RUTA_MODELO = RAIZ / "eval/ml/modelo.joblib"
RUTA_DATOS = RAIZ / "data/processed/desembarques.parquet"
Mes = Annotated[str, Field(pattern=r"^20[0-9]{2}-(0[1-9]|1[0-2])$")]


class SolicitudPronostico(BaseModel):
    especie: Annotated[str, Field(min_length=1, max_length=100)]
    mes: Mes
    puerto: Annotated[str, Field(min_length=1, max_length=100)] | None = None
    anomalia_escenario: FiniteFloat | None = None


class ReferenciaHistorica(BaseModel):
    ubicacion: str
    observaciones: int
    promedio: float | None


class Pronostico(BaseModel):
    especie: str
    mes: Mes
    ubicacion: Literal["Piura regional"] = "Piura regional"
    puerto_consultado: str | None = None
    estado: Literal["estimado", "sin_historial", "fuera_de_rango", "modelo_no_cargado"]
    modelo: str | None = None
    valor: float | None = None
    intervalo_80: tuple[float, float] | None = None
    intervalo_90: tuple[float, float] | None = None
    baseline: float | None = None
    referencia_historica: ReferenciaHistorica | None = None
    referencia_puerto: ReferenciaHistorica | None = None
    advertencias: list[str] = Field(default_factory=list)


@lru_cache(maxsize=4)
def _leer_version(ruta, modificacion):
    return joblib.load(ruta) if ruta.suffix == ".joblib" else pd.read_parquet(ruta)


def leer_archivo(ruta):
    ruta = Path(ruta)
    return _leer_version(ruta, ruta.stat().st_mtime_ns)


def preparar_fila(historia, especie, fecha):
    datos = crear_variables_temporales(historia, (especie,), hasta=fecha)
    fila = datos.loc[datos.fecha.eq(fecha)]
    return incorporar_variables_externas(
        fila,
        pd.read_csv(RAIZ / "data/raw/noaa_nino12.csv"),
        pd.read_csv(RAIZ / "data/raw/vedas.csv"),
    )


def pronosticar_desembarque(
    especie,
    mes,
    puerto=None,
    *,
    ruta_modelo=RUTA_MODELO,
    datos=None,
    anomalia_escenario=None,
) -> Pronostico:
    solicitud = SolicitudPronostico(
        especie=especie.strip().upper() if isinstance(especie, str) else especie,
        mes=mes,
        puerto=puerto.strip().upper() if isinstance(puerto, str) else puerto,
        anomalia_escenario=anomalia_escenario,
    )
    base = solicitud.model_dump(exclude={"puerto", "anomalia_escenario"})
    base["puerto_consultado"] = solicitud.puerto
    if solicitud.especie not in ESPECIES_OBJETIVO:
        return Pronostico(
            **base,
            estado="sin_historial",
            advertencias=["Especie fuera del piloto regional."],
        )
    try:
        paquete = leer_archivo(ruta_modelo)
    except FileNotFoundError:
        return Pronostico(
            **base,
            estado="modelo_no_cargado",
            advertencias=["Falta el artefacto de entrenamiento."],
        )
    if datos is None:
        try:
            datos = leer_archivo(RUTA_DATOS)
        except FileNotFoundError:
            return Pronostico(
                **base,
                estado="sin_historial",
                advertencias=["Falta el Parquet de desembarques procesados."],
            )
    if datos.empty:
        return Pronostico(
            **base,
            estado="sin_historial",
            advertencias=["No hay observaciones de desembarque disponibles."],
        )
    config = json.loads(
        (RAIZ / "data/splits/ml_split.json").read_text(encoding="utf-8")
    )
    fecha = pd.Timestamp(mes + "-01")
    corte = (datos.anio * 100 + datos.mes).max()
    ultimo = pd.Timestamp(int(corte // 100), int(corte % 100), 1)
    if (
        not pd.Timestamp(config["test"]["inicio"])
        <= fecha
        <= ultimo + pd.offsets.MonthBegin()
    ):
        return Pronostico(
            **base,
            estado="fuera_de_rango",
            advertencias=[
                "Consulta desde el primer mes de test hasta un mes después del corte."
            ],
        )
    historia = datos.loc[
        (datos.anio * 100 + datos.mes < fecha.year * 100 + fecha.month)
        & datos.especie.eq(solicitud.especie)
    ]
    if not historia.toneladas.notna().any():
        return Pronostico(
            **base,
            estado="sin_historial",
            advertencias=["No hay observaciones anteriores para la especie."],
        )
    fila = preparar_fila(historia, solicitud.especie, fecha)
    if pd.isna(fila.iloc[0].lag_1):
        return Pronostico(
            **base,
            estado="sin_historial",
            advertencias=[
                "Falta el desembarque regional del mes inmediatamente anterior."
            ],
        )
    avisos = [
        (
            "Proyección experimental de un paso a escala regional; corte de datos "
            f"{ultimo:%Y-%m}. Las consultas usan un archivo retrospectivo."
        )
    ]
    if paquete["experimental"]:
        avisos.append("La mejora frente al baseline no quedó demostrada en el test.")
    if pd.isna(fila.iloc[0].bandera_veda):
        avisos.append("Estado regulatorio mensual sin confirmar.")
    entrenamiento = paquete["fondo_shap"]
    maximo = entrenamiento.loc[
        entrenamiento.especie.eq(solicitud.especie), "lag_1"
    ].max()
    if fila.iloc[0].lag_1 > maximo:
        avisos.append(
            "El desembarque del mes previo supera el máximo del entrenamiento de la especie."
        )
    if solicitud.anomalia_escenario is not None:
        clima = entrenamiento.anomalia_nino12_lag2
        if not clima.min() <= solicitud.anomalia_escenario <= clima.max():
            return Pronostico(
                **base,
                estado="fuera_de_rango",
                advertencias=[
                    "Anomalía fuera del rango observado en el entrenamiento."
                ],
            )
        fila["anomalia_nino12_lag2"] = solicitud.anomalia_escenario
        avisos.append(
            "Escenario hipotético de sensibilidad a la anomalía; sin interpretación causal."
        )

    def referencia(datos_ref, ubicacion):
        volumenes = (
            datos_ref.loc[datos_ref.mes.eq(fecha.month)]
            .groupby("anio")
            .toneladas.sum(min_count=1)
            .dropna()
        )
        return ReferenciaHistorica(
            ubicacion=ubicacion,
            observaciones=len(volumenes),
            promedio=float(volumenes.mean()) if len(volumenes) else None,
        )

    ref_puerto = None
    if solicitud.puerto:
        ref_puerto = referencia(
            historia.loc[historia.puerto.eq(solicitud.puerto)], solicitud.puerto
        )
        avisos.append(
            "El puerto aporta una referencia histórica. La proyección corresponde a Piura."
        )
    punto = predecir(paquete["modelo"], fila)
    bandas = intervalos(paquete["cuantiles"], fila, punto)
    return Pronostico(
        **base,
        estado="estimado",
        modelo=paquete["nombre"],
        valor=float(punto[0]),
        intervalo_80=tuple(float(x[0]) for x in bandas[80]),
        intervalo_90=tuple(float(x[0]) for x in bandas[90]),
        baseline=float(predecir(paquete["baseline"], fila)[0]),
        referencia_historica=referencia(historia, "Piura regional"),
        referencia_puerto=ref_puerto,
        advertencias=avisos,
    )


def explicar_pronostico(especie, mes, *, datos=None, ruta_modelo=RUTA_MODELO):
    """Explicación del estimador antes del recorte no negativo."""
    import shap

    paquete = leer_archivo(ruta_modelo)
    if datos is None:
        datos = leer_archivo(RUTA_DATOS)
    fecha = pd.Timestamp(mes + "-01")
    fila = preparar_fila(datos, especie, fecha)
    prep, modelo = (paso for _, paso in paquete["modelo"].steps)
    fondo = prep.transform(paquete["fondo_shap"])
    shap_local = shap.TreeExplainer(
        modelo, data=fondo, feature_perturbation="interventional"
    )
    valores = shap_local.shap_values(
        prep.transform(fila[PREDICTORAS]), check_additivity=False
    )[0]
    return pd.Series(valores, index=prep.get_feature_names_out(), name="SHAP (TMB)")
