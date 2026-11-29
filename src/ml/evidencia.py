"""Genera evidencias de validación del piloto sin ajustar ni revaluar el modelo."""

import argparse
import json
import time
from pathlib import Path
from shutil import copy2

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

from src.core.escenario_ml import escenario_ml
from src.data.monitoreo import AGREGADOS, Filtros, filtrar, generar_reporte_monitoreo
from src.geo.loaders import cargar_puertos
from src.ml.pronostico import RAIZ, RUTA_MODELO, leer_archivo

matplotlib.use("Agg")
from matplotlib import pyplot as plt

CASOS = [
    ("ML01", "normal", "POTA", "DPA PAITA", "2025-10", "revision", True),
    ("ML02", "normal", "MERLUZA", None, "2026-07", "estimado", True),
    ("ML03", "difícil", "CONCHA DE ABANICO", "DPA YACILA", "2025-11", "revision", True),
    ("ML04", "error", "ANCHOVETA", "DPA PAITA", "2025-10", "sin_historial", False),
    ("ML05", "error", "POTA", "DPA PAITA", "2025-13", "entrada_invalida", False),
    ("ML06", "error", "POTA", "DPA PAITA", "2027-01", "fuera_de_rango", False),
]


def consulta(especie, puerto, mes):
    return escenario_ml.invoke({"especie": especie, "puerto": puerto, "mes": mes})


def evaluar_agente():
    resultados = []
    escenario = None
    for id_, tipo, especie, puerto, mes, esperado, debe_predecir in CASOS:
        estado = consulta(especie, puerto, mes)
        if id_ == "ML01":
            escenario = estado
        pronostico = estado.get("pronostico", {})
        valido = (pronostico.get("valor") is not None) == debe_predecir and (
            estado["estado"] in {"estimado", "revision"}
            if debe_predecir
            else estado["estado"] == esperado
        )
        if debe_predecir:
            valido &= (
                pronostico["ubicacion"] == "Piura regional"
                and pronostico["intervalo_90"][0]
                <= pronostico["valor"]
                <= pronostico["intervalo_90"][1]
                and estado["traza"]
                == ["pronostico", "monitoreo", "recuperacion", "sintesis"]
            )
        if id_ == "ML01":
            valido &= bool(
                estado["fragmentos"]
                and pronostico["referencia_puerto"]["observaciones"]
            )
        if id_ == "ML03":
            valido &= not estado["fragmentos"]
        resultados.append(
            {
                "id": id_,
                "tipo": tipo,
                "especie": especie,
                "puerto": puerto,
                "mes": mes,
                "esperado": "estimado o revision" if debe_predecir else esperado,
                "observado": estado["estado"],
                "traza": " → ".join(estado["traza"]),
                "fragmentos": len(estado.get("fragmentos", [])),
                "pasa": valido,
            }
        )
    return pd.DataFrame(resultados), escenario


def tiempos():
    filtros = Filtros(inicio="2025-01", fin="2026-07", especie="POTA")
    operaciones = {
        "leer_agregado_parquet": lambda: pd.read_parquet(AGREGADOS),
        "filtrar_y_resumir_datos": lambda: generar_reporte_monitoreo(
            filtros, datos=leer_archivo(AGREGADOS)
        ),
        "acceso_modelo_cache": lambda: leer_archivo(RUTA_MODELO),
        "escenario_2_grafo": lambda: consulta("POTA", "DPA PAITA", "2025-10"),
    }
    resumen = {}
    for nombre, operacion in operaciones.items():
        operacion()
        muestras = []
        for _ in range(30):
            inicio = time.perf_counter()
            operacion()
            muestras.append((time.perf_counter() - inicio) * 1000)
        resumen[nombre] = {
            "mediana_ms": float(np.median(muestras)),
            "p95_ms": float(np.percentile(muestras, 95)),
            "n": len(muestras),
        }
    return resumen


def exportar_estaticas():
    carpeta = RAIZ / "docs/figuras"
    carpeta.mkdir(exist_ok=True)
    for archivo in ("evaluacion_final.png", "shap.png", "permutacion.png"):
        copy2(RAIZ / "eval/ml" / archivo, carpeta / archivo)
    limites = RAIZ / "data/geo/piura.geojson"
    mapa = cargar_puertos()
    fig, ax = plt.subplots(figsize=(8, 6), constrained_layout=True)
    if limites.exists():
        regiones = gpd.read_file(limites).to_crs(mapa.crs)
        regiones.plot(ax=ax, color="#e4edf2", edgecolor="#587280", linewidth=0.8)
    agregado = pd.read_parquet(AGREGADOS)
    filtros = Filtros(inicio="2022-01", fin="2026-07")
    volumen = filtrar(agregado, filtros).groupby("puerto").toneladas.sum(min_count=1)
    mapa = mapa.merge(volumen.rename("toneladas"), on="puerto")
    escala = 120 / mapa.toneladas.max()
    mapa.plot(
        ax=ax, color="#027d78", markersize=mapa.toneladas * escala, edgecolor="#092537"
    )
    for volumen_referencia in (10_000, 50_000):
        ax.scatter(
            [],
            [],
            s=volumen_referencia * escala,
            color="#027d78",
            edgecolor="#092537",
            label=f"{volumen_referencia:,}".replace(",", " ") + " TMB",
        )
    ax.legend(
        title="Volumen acumulado", loc="lower right", fontsize=8, title_fontsize=8
    )
    posiciones = {
        "DPA EL NURO": (10, -9),
        "DPA LOS ORGANOS": (13, 0),
        "DPA YACILA": (10, -10),
        "DPA PARACHIQUE": (12, -9),
    }
    for punto in mapa.itertuples():
        ax.annotate(
            punto.puerto.removeprefix("DPA "),
            (punto.longitud, punto.latitud),
            xytext=posiciones.get(punto.puerto, (10, 2)),
            textcoords="offset points",
            fontsize=7,
            va="center",
        )
    ax.set(
        title="Puntos de desembarque georreferenciados · Piura",
        xlabel="Longitud (°)",
        ylabel="Latitud (°)",
    )
    ax.text(
        0,
        -0.16,
        "DIREPRO Piura · ene 2022–jul 2026 · Coordenadas oficiales citadas en data/geo/puertos.csv",
        transform=ax.transAxes,
        fontsize=7,
    )
    fig.savefig(carpeta / "mapa_piura.png", dpi=300)
    plt.close(fig)


def errores(salida):
    informe = json.loads((RAIZ / "eval/ml/resultados.json").read_text(encoding="utf-8"))
    elegido = informe["modelo_elegido"]
    registros = pd.DataFrame(informe["modelos"][elegido]["predicciones"]).query(
        "particion == 'test'"
    )
    tabla = registros.assign(
        error_absoluto=registros.residuo.abs(),
        fuera_80=~registros.toneladas.between(
            registros.inferior_80, registros.superior_80
        ),
        fuera_90=~registros.toneladas.between(
            registros.inferior_90, registros.superior_90
        ),
    ).sort_values("error_absoluto", ascending=False)
    tabla.to_csv(salida / "errores_test.csv", index=False)


def escribir_json(ruta, datos):
    ruta.write_text(
        json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=RAIZ / "eval")
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    casos, escenario = evaluar_agente()
    casos.to_csv(args.salida / "agente_tareas_ml.csv", index=False)
    escribir_json(args.salida / "escenario_2.json", escenario)
    escribir_json(args.salida / "tiempos_ml.json", tiempos())
    errores(args.salida)
    exportar_estaticas()
    if not casos.pasa.all():
        raise SystemExit(
            "Hay consultas de agente que no cumplen el resultado esperado."
        )
