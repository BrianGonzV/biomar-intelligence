"""Flujo LangGraph del escenario de puerto, periodo y pronóstico regional."""

from functools import lru_cache
from typing import TypedDict

import pandas as pd
from langgraph.graph import END, START, StateGraph
from pydantic import ValidationError
from sklearn.feature_extraction.text import TfidfVectorizer

from src.data.monitoreo import generar_reporte_monitoreo
from src.ml.pronostico import RAIZ, pronosticar_desembarque


class EstadoEscenario(TypedDict, total=False):
    especie: str
    puerto: str | None
    mes: str
    pronostico: dict
    monitoreo: dict
    fragmentos: list[dict]
    traza: list[str]
    estado: str
    mensaje: str


def pronosticar(estado):
    try:
        pronostico = pronosticar_desembarque(
            estado["especie"], estado["mes"], estado.get("puerto")
        )
    except ValidationError:
        return {
            "estado": "entrada_invalida",
            "traza": ["pronostico"],
            "mensaje": "Indica un mes válido con formato AAAA-MM.",
        }
    return {
        "pronostico": pronostico.model_dump(mode="json"),
        "estado": pronostico.estado,
        "traza": ["pronostico"],
    }


def monitorear(estado):
    referencia = (pd.Timestamp(estado["mes"]) - pd.DateOffset(years=1)).strftime(
        "%Y-%m"
    )
    periodo = {
        "inicio": referencia,
        "fin": referencia,
        "especie": estado["pronostico"]["especie"],
        "puerto": estado.get("puerto"),
    }
    reporte = generar_reporte_monitoreo(periodo)
    return {
        "monitoreo": reporte.model_dump(mode="json"),
        "traza": [*estado["traza"], "monitoreo"],
    }


@lru_cache(maxsize=1)
def _corpus():
    normas = pd.read_csv(RAIZ / "data/raw/vedas.csv")
    corpus = normas.assign(
        texto=lambda t: (
            t.especie
            + " · "
            + t.tipo
            + " · inicio "
            + t.inicio
            + " · ámbito "
            + t.ambito
            + " · "
            + t.norma
        )
    )
    vectorizador = TfidfVectorizer(strip_accents="unicode")
    return corpus, vectorizador, vectorizador.fit_transform(corpus.texto)


def recuperar(estado):
    corpus, vectorizador, matriz = _corpus()
    especie = estado["pronostico"]["especie"]
    consulta = vectorizador.transform([f"{especie} veda suspensión extractiva"])
    puntajes = (matriz @ consulta.T).toarray().ravel()
    disponibles = corpus.loc[
        corpus.especie.eq(especie) & corpus.publicacion.lt(estado["mes"] + "-01")
    ].assign(
        relevancia=puntajes[
            corpus.especie.eq(especie) & corpus.publicacion.lt(estado["mes"] + "-01")
        ]
    )
    fragmentos = disponibles.loc[disponibles.relevancia.ge(0.15)].nlargest(
        2, "relevancia"
    )
    return {
        "fragmentos": fragmentos[["texto", "url", "relevancia"]].to_dict("records"),
        "traza": [*estado["traza"], "recuperacion"],
    }


def sintetizar(estado):
    pronostico = estado["pronostico"]
    valor = pronostico["valor"]
    bajo, alto = pronostico["intervalo_90"]
    requiere_revision = (alto - bajo) >= max(valor, 1)
    mensaje = f"Proyección regional de {valor:,.1f} TMB. Intervalo nominal 90 % [{bajo:,.1f}, {alto:,.1f}] TMB."
    if requiere_revision:
        mensaje += " Intervalo amplio. Requiere revisión humana antes de usarlo."
    if not estado["fragmentos"]:
        mensaje += " Sin respaldo documental dentro del corpus del piloto."
    return {
        "mensaje": mensaje,
        "estado": "revision" if requiere_revision else "estimado",
        "traza": [*estado["traza"], "sintesis"],
    }


grafo = StateGraph(EstadoEscenario)
grafo.add_node("pronostico", pronosticar)
grafo.add_node("monitoreo", monitorear)
grafo.add_node("recuperacion", recuperar)
grafo.add_node("sintesis", sintetizar)
grafo.add_edge(START, "pronostico")
grafo.add_conditional_edges(
    "pronostico", lambda e: e["estado"] == "estimado", {True: "monitoreo", False: END}
)
grafo.add_edge("monitoreo", "recuperacion")
grafo.add_edge("recuperacion", "sintesis")
grafo.add_edge("sintesis", END)
escenario_ml = grafo.compile()
