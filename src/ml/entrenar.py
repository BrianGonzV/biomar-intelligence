"""Entrena, congela la selección y evalúa el test reservado de BioMar."""

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import joblib
import matplotlib
import mlflow
import mlflow.sklearn
import numpy as np
import optuna
import pandas as pd
import shap
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

from src.ml.baseline import ajustar_baseline
from src.ml.features import crear_variables_temporales, incorporar_variables_externas
from src.ml.pipelines import (
    PREDICTORAS,
    SEMILLA,
    crear_pipeline,
    dividir,
    intervalos,
    predecir,
    ventanas_temporales,
)

matplotlib.use("Agg")
from matplotlib import pyplot as plt

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "eval/ml"
CORTE = RAIZ / "data/splits/ml_split.json"
DESEMBARQUES = RAIZ / "data/processed/desembarques.parquet"
CLIMA = RAIZ / "data/raw/noaa_nino12.csv"
VEDAS = RAIZ / "data/raw/vedas.csv"


def guardar_json(ruta, datos):
    ruta.write_text(
        json.dumps(datos, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def metricas(real, pred):
    return {
        "mae": float(mean_absolute_error(real, pred)),
        "rmse": float(root_mean_squared_error(real, pred)),
        "n": len(real),
    }


def optimizar(nombre, train, ventanas, n_trials):
    def objetivo(trial):
        parametros = {
            "n_estimators": trial.suggest_int("n_estimators", 50, 150, step=25),
            "max_depth": trial.suggest_int("max_depth", 1 if nombre == "GBR" else 2, 6),
            "min_samples_leaf": trial.suggest_int("min_samples_leaf", 2, 7),
        }
        if nombre == "GBR":
            parametros["learning_rate"] = trial.suggest_float(
                "learning_rate", 0.025, 0.15, log=True
            )
        errores = []
        for i, j in ventanas:
            ajuste, prueba = train.iloc[i], train.iloc[j]
            modelo = crear_pipeline(nombre, parametros).fit(
                ajuste[PREDICTORAS], ajuste.toneladas
            )
            errores.append(
                mean_absolute_error(prueba.toneladas, predecir(modelo, prueba))
            )
        trial.set_user_attr("mae_por_ventana", errores)
        return float(np.mean(errores))

    estudio = optuna.create_study(
        study_name=nombre,
        sampler=optuna.samplers.TPESampler(seed=SEMILLA),
        direction="minimize",
    )
    estudio.optimize(objetivo, n_trials=n_trials)
    return estudio


def graficar_barras(serie, titulo, ruta):
    ax = serie.sort_values().plot.barh(figsize=(8, 5), title=titulo)
    fig = ax.figure
    fig.tight_layout()
    fig.savefig(ruta, dpi=300, bbox_inches="tight")
    plt.close(fig)


def explicabilidad(modelo, train, val, salida):
    perm = permutation_importance(
        modelo,
        val[PREDICTORAS],
        val.toneladas,
        scoring="neg_mean_absolute_error",
        n_repeats=20,
        random_state=SEMILLA,
    )
    prep, estimador = modelo.steps[0][1], modelo.steps[1][1]
    fondo = prep.transform(train[PREDICTORAS])
    nombres = prep.get_feature_names_out()
    explicador = shap.TreeExplainer(
        estimador, data=fondo, feature_perturbation="interventional"
    )
    contribucion = explicador.shap_values(
        prep.transform(val[PREDICTORAS]), check_additivity=False
    )
    shap_global = pd.Series(np.abs(contribucion).mean(axis=0), index=nombres)
    permutacion = pd.Series(perm.importances_mean, index=PREDICTORAS)
    graficar_barras(
        shap_global, "SHAP medio absoluto (TMB) · validación", salida / "shap.png"
    )
    graficar_barras(
        permutacion,
        "Aumento medio de MAE por permutación (TMB) · validación",
        salida / "permutacion.png",
    )
    return {"shap": shap_global.to_dict(), "permutacion": permutacion.to_dict()}


def evaluar(modelo, partes, cuantiles=None):
    salida = {}
    filas = []
    for segmento, parte in partes.items():
        pred = predecir(modelo, parte)
        tabla = parte[["fecha", "especie", "toneladas"]].assign(prediccion=pred)
        tabla["residuo"] = tabla.toneladas - tabla.prediccion
        resumen = metricas(tabla.toneladas, pred)
        if cuantiles:
            resumen["cobertura"] = {}
            for nivel, (bajo, alto) in intervalos(cuantiles, parte, pred).items():
                tabla[f"inferior_{nivel}"] = bajo
                tabla[f"superior_{nivel}"] = alto
                cubre = (tabla.toneladas >= bajo) & (tabla.toneladas <= alto)
                resumen["cobertura"][str(nivel)] = {
                    "nominal": nivel / 100,
                    "empirica": float(cubre.mean()),
                    "aciertos": int(cubre.sum()),
                    "ancho_medio": float(np.mean(alto - bajo)),
                }
        tabla["fecha"] = tabla.fecha.dt.strftime("%Y-%m")
        for nombre in ("especie", "fecha"):
            resumen["por_" + ("mes" if nombre == "fecha" else nombre)] = {
                clave: metricas(grupo.toneladas, grupo.prediccion)
                for clave, grupo in tabla.groupby(nombre)
            }
        salida[segmento] = resumen
        filas.extend(tabla.assign(particion=segmento).to_dict(orient="records"))
    return {"metricas": salida, "predicciones": filas}


def bootstrap(resultados, candidato):
    def error(nombre):
        filas = pd.DataFrame(resultados[nombre]["predicciones"])
        return (
            filas.loc[filas.particion.eq("test")]
            .set_index(["fecha", "especie"])
            .residuo.abs()
        )

    diferencia = (error(candidato) - error("baseline")).groupby(level="fecha").mean()
    valores = diferencia.to_numpy()
    # Bloques circulares de tres meses; cada mes conserva las tres especies.
    rng = np.random.default_rng(SEMILLA)
    inicios = rng.integers(len(valores), size=(2000, int(np.ceil(len(valores) / 3))))
    indices = ((inicios[:, :, None] + np.arange(3)) % len(valores)).reshape(2000, -1)
    muestras = valores[indices[:, : len(valores)]].mean(axis=1)
    return {
        "delta_mae": float(valores.mean()),
        "ic95": np.quantile(muestras, [0.025, 0.975]).tolist(),
        "repeticiones": len(muestras),
        "bloque_meses": 3,
    }


def figuras_finales(resultados, elegido, salida):
    registros = pd.DataFrame(resultados[elegido]["predicciones"])
    test = registros.loc[registros.particion.eq("test")].assign(
        fecha=lambda x: pd.to_datetime(x.fecha)
    )
    baseline = pd.DataFrame(resultados["baseline"]["predicciones"]).query(
        "particion == 'test'"
    )
    fig, ejes = plt.subplots(3, 2, figsize=(12, 9), constrained_layout=True)
    for (especie, grupo), (serie, residuos) in zip(test.groupby("especie"), ejes):
        referencia = baseline.loc[baseline.especie.eq(especie)]
        serie.plot(grupo.fecha, grupo.toneladas, "o-", label="Observado")
        serie.plot(grupo.fecha, grupo.prediccion, "s-", label=elegido)
        serie.plot(grupo.fecha, referencia.prediccion, "--", label="Baseline")
        serie.fill_between(
            grupo.fecha,
            grupo.inferior_90,
            grupo.superior_90,
            alpha=0.22,
            label="Intervalo 90 %",
        )
        residuos.axhline(0, color="black", linewidth=1)
        residuos.scatter(grupo.fecha, grupo.residuo, marker="x")
        serie.set(title=especie, ylabel="TMB")
        residuos.set(ylabel="Real − predicho (TMB)")
        for eje in (serie, residuos):
            eje.tick_params(axis="x", labelrotation=30)
    ejes[0, 0].legend(fontsize=8)
    fig.suptitle(
        "Desembarques regionales de Piura · DIREPRO · test agosto 2025–julio 2026"
    )
    fig.savefig(salida / "evaluacion_final.png", dpi=300)
    plt.close(fig)


def ejecutar(salida=SALIDA, n_trials=16):
    salida = Path(salida).resolve()
    salida.mkdir(parents=True, exist_ok=True)
    archivo_resultados = salida / "resultados.json"
    if archivo_resultados.exists():
        raise FileExistsError(
            "El test de esta corrida ya se evaluó. Consulta resultados.json."
        )
    config = json.loads(CORTE.read_text(encoding="utf-8"))
    historia = crear_variables_temporales(pd.read_parquet(DESEMBARQUES))
    datos = incorporar_variables_externas(
        historia, pd.read_csv(CLIMA), pd.read_csv(VEDAS)
    )
    partes = dividir(datos.dropna(subset="toneladas"), config)
    train, val = partes["entrenamiento"], partes["validacion"]
    ventanas = list(ventanas_temporales(train, **config["cv"]))
    modelos = {"baseline": ajustar_baseline(train)}
    estudios = {}
    for nombre in ("RF", "GBR"):
        estudio = optimizar(nombre, train, ventanas, n_trials)
        estudios[nombre] = estudio
        modelos[nombre] = crear_pipeline(nombre, estudio.best_params).fit(
            train[PREDICTORAS], train.toneladas
        )
        estudio.trials_dataframe().to_csv(salida / f"optuna_{nombre}.csv", index=False)
        if n_trials > 1:
            importancia = pd.Series(optuna.importance.get_param_importances(estudio))
            graficar_barras(
                importancia,
                f"Optuna · importancia de hiperparámetros · {nombre}",
                salida / f"optuna_importancia_{nombre}.png",
            )

    comparacion_val = {
        nombre: metricas(val.toneladas, predecir(modelo, val))
        for nombre, modelo in modelos.items()
    }
    elegido = min(estudios, key=lambda nombre: comparacion_val[nombre]["mae"])
    cuantiles = {
        q: crear_pipeline(
            "GBR", {**estudios["GBR"].best_params, "loss": "quantile", "alpha": q}
        ).fit(train[PREDICTORAS], train.toneladas)
        for q in (0.05, 0.10, 0.90, 0.95)
    }
    explica = explicabilidad(modelos[elegido], train, val, salida)
    versiones = {
        paquete: version(paquete)
        for paquete in (
            "scikit-learn",
            "optuna",
            "shap",
            "pandas",
            "joblib",
            "mlflow-skinny",
        )
    }
    manifiesto = {
        "semilla": SEMILLA,
        "modelo_elegido": elegido,
        "validacion": comparacion_val,
        "criterio": "Menor MAE de validación entre RF y GBR. Baseline como referencia.",
        "hashes_sha256": {
            str(p.relative_to(RAIZ)).replace("\\", "/"): hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
            for p in (CORTE, DESEMBARQUES, CLIMA, VEDAS)
        },
        "versiones": versiones,
        "cv": [
            {
                "entrenamiento_fin": train.iloc[i].fecha.max().strftime("%Y-%m"),
                "validacion_inicio": train.iloc[j].fecha.min().strftime("%Y-%m"),
                "validacion_fin": train.iloc[j].fecha.max().strftime("%Y-%m"),
            }
            for i, j in ventanas
        ],
        "estudios": {
            nombre: {
                "parametros": estudio.best_params,
                "mae_cv": estudio.best_value,
                "n_trials": n_trials,
            }
            for nombre, estudio in estudios.items()
        },
    }
    guardar_json(salida / "seleccion.json", manifiesto)
    resultados = {
        nombre: evaluar(modelo, partes, cuantiles if nombre == elegido else None)
        for nombre, modelo in modelos.items()
    }
    comparacion = {nombre: bootstrap(resultados, nombre) for nombre in estudios}
    archivo_modelo = salida / "modelo.joblib"
    joblib.dump(
        {
            "modelo": modelos[elegido],
            "cuantiles": cuantiles,
            "baseline": modelos["baseline"],
            "nombre": elegido,
            "desde": config["validacion"]["inicio"],
            "fondo_shap": train[PREDICTORAS],
            "versiones": versiones,
            "datos_sha256": manifiesto["hashes_sha256"],
            "experimental": comparacion[elegido]["delta_mae"] >= 0
            or comparacion[elegido]["ic95"][1] >= 0,
        },
        archivo_modelo,
        compress=3,
    )
    figuras_finales(resultados, elegido, salida)
    # Se preservan las predicciones antes de cualquier operación de registro.
    guardar_json(
        archivo_resultados,
        {
            **manifiesto,
            "unidad": "TMB",
            "nivel": "Piura regional",
            "protocolo": "Un paso retrospectivo con observaciones previas al objetivo.",
            "por_puerto": None,
            "modelos": resultados,
            "bootstrap": comparacion,
            "explicabilidad": explica,
        },
    )
    registrar(salida)


def registrar(salida):
    salida = Path(salida).resolve()
    if (salida / "registro_mlflow.json").exists() and (salida / "mlflow.db").exists():
        return
    informe = json.loads((salida / "resultados.json").read_text(encoding="utf-8"))
    paquete = joblib.load(salida / "modelo.joblib")
    uri = "sqlite:///" + (salida / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)
    mlflow.set_experiment("BioMar Piura mensual")
    registro = {}
    for nombre, modelo in informe["modelos"].items():
        with mlflow.start_run(run_name=nombre) as run:
            mlflow.log_params(
                {
                    "semilla": informe["semilla"],
                    "nivel": informe["nivel"],
                    **informe["estudios"].get(nombre, {}).get("parametros", {}),
                }
            )
            mlflow.log_metrics(
                {
                    f"{segmento}_{metrica}": metricas[metrica]
                    for segmento, metricas in modelo["metricas"].items()
                    for metrica in ("mae", "rmse")
                }
            )
            mlflow.log_artifact(str(salida / "resultados.json"))
            mlflow.log_artifact(str(salida / "seleccion.json"))
            if nombre in informe["estudios"]:
                mlflow.log_artifact(str(salida / f"optuna_{nombre}.csv"))
            registro[nombre] = {"run_id": run.info.run_id}
            if nombre == informe["modelo_elegido"]:
                mlflow.log_artifact(str(salida / "modelo.joblib"))
                mlflow.log_metrics(
                    {
                        f"test_cobertura_{nivel}": datos["empirica"]
                        for nivel, datos in modelo["metricas"]["test"][
                            "cobertura"
                        ].items()
                    }
                )
                version_registro = mlflow.sklearn.log_model(
                    paquete["modelo"],
                    name="pipeline",
                    registered_model_name="biomar-piura",
                    input_example=paquete["fondo_shap"].tail(3),
                    skops_trusted_types=["numpy.dtype", "sklearn.tree._tree.Tree"],
                ).registered_model_version
                registro[nombre]["version_registry"] = str(version_registro)
    guardar_json(salida / "registro_mlflow.json", registro)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    parser.add_argument("--trials", type=int, default=16)
    parser.add_argument("--solo-registro", action="store_true")
    args = parser.parse_args()
    if args.solo_registro:
        registrar(args.salida)
    elif args.trials < 1:
        parser.error("--trials debe ser positivo")
    else:
        ejecutar(args.salida, args.trials)
