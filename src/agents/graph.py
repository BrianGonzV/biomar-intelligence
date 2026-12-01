"""Grafo LangGraph para resultados multimodales con aprobación humana obligatoria."""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, TypedDict

import yaml
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from src.agents.tools import herramientas_por_defecto
from src.rag.retriever import HybridRetriever

RAIZ = Path(__file__).resolve().parents[2]


class EstadoAgente(TypedDict, total=False):
    imagen: bytes | None
    especie_solicitada: str | None
    especie: str | None
    origen_especie: str | None
    puerto: str | None
    mes: str
    vision: dict[str, Any]
    pronostico: dict[str, Any]
    monitoreo: dict[str, Any]
    recuperacion: dict[str, Any]
    incertidumbres: list[str]
    errores: list[dict[str, str]]
    llamadas_herramientas: list[dict[str, Any]]
    traza: list[dict[str, Any]]
    revision: dict[str, Any]
    rondas_revision: int
    decision: str
    estado: str
    informe: dict[str, Any]


class DependenciasAgente(TypedDict):
    identificar_especie: Callable[[bytes], Any]
    pronosticar_desembarque: Callable[[str, str, str | None], Any]
    buscar_ficha_especie: Callable[[str], Any]
    generar_reporte_monitoreo: Callable[
        [str, str, str | None, str], Any
    ]


def _a_dict(resultado: Any) -> dict[str, Any]:
    if hasattr(resultado, "model_dump"):
        return resultado.model_dump(mode="json")
    if isinstance(resultado, dict):
        return resultado
    raise TypeError("Las herramientas deben devolver un modelo Pydantic o un dict.")


def _catalogo() -> set[str]:
    ruta = RAIZ / "configs/vision_clases.yaml"
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    return {str(clase["id"]) for clase in datos["clases"]}


def _normalizar_especie(especie: str) -> str:
    return " ".join(especie.replace("_", " ").split()).upper()


def _ejecutar_herramienta(
    estado: EstadoAgente,
    nombre: str,
    argumentos: dict[str, Any],
    herramienta: Callable[..., Any],
    *args: Any,
) -> tuple[dict[str, Any] | None, list[dict[str, Any]], list[dict[str, Any]], list[dict[str, str]]]:
    inicio = time.perf_counter()
    llamadas = list(estado.get("llamadas_herramientas", []))
    traza = list(estado.get("traza", []))
    errores = list(estado.get("errores", []))
    try:
        resultado = _a_dict(herramienta(*args))
    except (ValueError, FileNotFoundError, RuntimeError, OSError, TimeoutError) as exc:
        resultado = None
        error = {
            "herramienta": nombre,
            "tipo": type(exc).__name__,
            "mensaje": str(exc),
        }
        errores.append(error)
    duracion = round((time.perf_counter() - inicio) * 1000, 3)
    estado_llamada = "error" if resultado is None else "ok"
    llamadas.append(
        {
            "nombre": nombre,
            "argumentos": argumentos,
            "estado": estado_llamada,
            "duracion_ms": duracion,
        }
    )
    traza.append(
        {
            "nodo": nombre,
            "estado": estado_llamada,
            "duracion_ms": duracion,
        }
    )
    return resultado, llamadas, traza, errores


def crear_grafo_agente(
    dependencias: DependenciasAgente,
    *,
    checkpointer: Any | None = None,
    especies_permitidas: set[str] | None = None,
):
    """Crea un flujo reanudable; la salida final no se emite sin decisión humana."""
    permitidas = especies_permitidas or _catalogo()

    def clasificar(estado: EstadoAgente) -> dict[str, Any]:
        imagen = estado.get("imagen")
        if not imagen:
            manual = estado.get("especie_solicitada")
            return {
                "imagen": None,
                "especie": manual.upper() if manual else None,
                "origen_especie": "manual" if manual else None,
                "vision": {
                    "estado": "omitida",
                    "advertencias": ["No se proporcionó una fotografía."],
                },
                "traza": [
                    *estado.get("traza", []),
                    {"nodo": "clasificar_especie", "estado": "omitida"},
                ],
            }
        resultado, llamadas, traza, errores = _ejecutar_herramienta(
            estado,
            "identificar_especie",
            {"imagen_proporcionada": True},
            dependencias["identificar_especie"],
            imagen,
        )
        if resultado is None:
            vision = {"estado": "error_inferencia"}
            especie = estado.get("especie_solicitada")
        else:
            vision = resultado
            especie = (
                resultado.get("especie")
                if resultado.get("estado") == "ok"
                else estado.get("especie_solicitada")
            )
        return {
            "imagen": None,
            "vision": vision,
            "especie": especie.upper() if especie else None,
            "origen_especie": (
                "vision"
                if resultado and resultado.get("estado") == "ok"
                else "manual"
                if especie
                else None
            ),
            "llamadas_herramientas": llamadas,
            "traza": [*traza, {"nodo": "clasificar_especie", "estado": vision["estado"]}],
            "errores": errores,
        }

    def pronosticar(estado: EstadoAgente) -> dict[str, Any]:
        especie = estado.get("especie")
        if not especie:
            return {
                "pronostico": {"estado": "no_ejecutado"},
                "incertidumbres": [
                    *estado.get("incertidumbres", []),
                    "No hay una especie disponible para el pronóstico.",
                ],
                "traza": [*estado.get("traza", []), {"nodo": "pronosticar", "estado": "omitido"}],
            }
        especie = _normalizar_especie(especie)
        resultado, llamadas, traza, errores = _ejecutar_herramienta(
            estado,
            "pronosticar_desembarque",
            {"especie": especie, "mes": estado["mes"], "puerto": estado.get("puerto")},
            dependencias["pronosticar_desembarque"],
            especie,
            estado["mes"],
            estado.get("puerto"),
        )
        pronostico = resultado or {"estado": "error"}
        incertidumbres = list(estado.get("incertidumbres", []))
        if pronostico.get("estado") != "estimado":
            incertidumbres.append(
                f"Pronóstico no disponible: {pronostico.get('estado', 'error')}."
            )
        return {
            "pronostico": pronostico,
            "incertidumbres": incertidumbres,
            "llamadas_herramientas": llamadas,
            "traza": traza,
            "errores": errores,
        }

    def monitorear(estado: EstadoAgente) -> dict[str, Any]:
        especie = estado.get("especie")
        pronostico = estado.get("pronostico", {})
        if not especie or pronostico.get("estado") != "estimado":
            return {
                "monitoreo": {"estado": "no_ejecutado"},
                "traza": [*estado.get("traza", []), {"nodo": "monitorear", "estado": "omitido"}],
            }
        especie = _normalizar_especie(especie)
        resultado, llamadas, traza, errores = _ejecutar_herramienta(
            estado,
            "generar_reporte_monitoreo",
            {"inicio": estado["mes"], "fin": estado["mes"], "puerto": estado.get("puerto"), "especie": especie},
            dependencias["generar_reporte_monitoreo"],
            estado["mes"],
            estado["mes"],
            estado.get("puerto"),
            especie,
        )
        return {
            "monitoreo": resultado or {"estado": "error"},
            "llamadas_herramientas": llamadas,
            "traza": traza,
            "errores": errores,
        }

    def recuperar(estado: EstadoAgente) -> dict[str, Any]:
        especie = estado.get("especie")
        if not especie:
            resultado = {"sin_respaldo": True, "results": [], "reason": "especie_ausente"}
            return {
                "recuperacion": resultado,
                "incertidumbres": [
                    *estado.get("incertidumbres", []),
                    "No hay especie para filtrar la búsqueda documental.",
                ],
                "traza": [*estado.get("traza", []), {"nodo": "consultar_fichas", "estado": "omitido"}],
            }
        especie = _normalizar_especie(especie)
        resultado, llamadas, traza, errores = _ejecutar_herramienta(
            estado,
            "buscar_ficha_especie",
            {"especie": especie},
            dependencias["buscar_ficha_especie"],
            especie,
        )
        recuperacion = resultado or {
            "sin_respaldo": True,
            "results": [],
            "reason": "error_en_busqueda",
        }
        incertidumbres = list(estado.get("incertidumbres", []))
        if recuperacion.get("sin_respaldo"):
            incertidumbres.append("La búsqueda RAG no encontró respaldo suficiente.")
        return {
            "recuperacion": recuperacion,
            "incertidumbres": incertidumbres,
            "llamadas_herramientas": llamadas,
            "traza": traza,
            "errores": errores,
        }

    def evaluar_incertidumbre(estado: EstadoAgente) -> dict[str, Any]:
        incertidumbres = list(estado.get("incertidumbres", []))
        vision = estado.get("vision", {})
        if estado.get("imagen") is None and vision.get("estado") == "omitida":
            if estado.get("especie"):
                incertidumbres.append(
                    "La especie fue indicada manualmente; no hubo clasificación visual."
                )
        elif vision.get("estado") != "ok":
            incertidumbres.append(
                "La clasificación visual no produjo una identificación confirmada."
            )
        monitoreo = estado.get("monitoreo", {})
        observaciones = monitoreo.get("observaciones", [])
        if "toneladas" in monitoreo and monitoreo["toneladas"] is None:
            incertidumbres.append(
                "El monitoreo no encontró toneladas observadas para el periodo."
            )
        elif any(observacion.get("toneladas") is None for observacion in observaciones):
            incertidumbres.append("El monitoreo tiene meses sin datos observados.")
        pronostico = estado.get("pronostico", {})
        intervalo = pronostico.get("intervalo_90")
        valor = pronostico.get("valor")
        if (
            pronostico.get("estado") == "estimado"
            and intervalo
            and valor is not None
            and intervalo[1] - intervalo[0] >= max(float(valor), 1.0)
        ):
            incertidumbres.append("El intervalo del pronóstico es amplio.")
        deduplicadas = list(dict.fromkeys(incertidumbres))
        return {
            "incertidumbres": deduplicadas,
            "revision": {
                "estado": "pendiente",
                "requerida": True,
                "incertidumbres": deduplicadas,
            },
            "traza": [*estado.get("traza", []), {"nodo": "validar_incertidumbre", "estado": "revision_requerida"}],
        }

    def revision_humana(estado: EstadoAgente) -> dict[str, Any]:
        opciones = ["aprobar", "corregir_especie", "rechazar"]
        if estado.get("rondas_revision", 0) >= 1:
            opciones = ["aprobar", "rechazar"]
        respuesta = interrupt(
            {
                "mensaje": "Revisa los resultados antes de generar el informe.",
                "especie": estado.get("especie"),
                "origen_especie": estado.get("origen_especie"),
                "incertidumbres": estado.get("incertidumbres", []),
                "pronostico": estado.get("pronostico"),
                "recuperacion": estado.get("recuperacion"),
                "opciones": opciones,
            }
        )
        if not isinstance(respuesta, dict) or respuesta.get("accion") not in opciones:
            raise ValueError(f"La decisión humana debe ser una de estas opciones: {opciones}.")
        decision = respuesta["accion"]
        resultado = {
            "revision": {
                "estado": decision,
                "requerida": True,
                "incertidumbres": estado.get("incertidumbres", []),
            },
            "decision": decision,
            "rondas_revision": estado.get("rondas_revision", 0) + 1,
            "traza": [
                *estado.get("traza", []),
                {"nodo": "revision_especialista", "estado": decision},
            ],
        }
        if decision == "corregir_especie":
            especie_corregida = respuesta.get("especie")
            if not isinstance(especie_corregida, str):
                raise ValueError("La corrección debe incluir una especie del catálogo.")
            especie_corregida = especie_corregida.strip().upper()
            if especie_corregida not in permitidas:
                raise ValueError("La especie corregida no pertenece al catálogo piloto.")
            resultado.update(
                {
                    "especie": especie_corregida,
                    "origen_especie": "correccion_humana",
                    "incertidumbres": [],
                    "pronostico": {},
                    "monitoreo": {},
                    "recuperacion": {},
                }
            )
        return resultado

    def generar_informe(estado: EstadoAgente) -> dict[str, Any]:
        informe = {
            "especie": estado.get("especie"),
            "origen_especie": estado.get("origen_especie"),
            "puerto": estado.get("puerto"),
            "mes": estado.get("mes"),
            "vision": estado.get("vision"),
            "pronostico": estado.get("pronostico"),
            "monitoreo": estado.get("monitoreo"),
            "evidencia": estado.get("recuperacion"),
            "incertidumbres": estado.get("incertidumbres", []),
            "decision_humana": estado.get("decision"),
            "llamadas_herramientas": estado.get("llamadas_herramientas", []),
            "traza": estado.get("traza", []),
            "errores": estado.get("errores", []),
        }
        return {"informe": informe, "estado": "aprobado"}

    def rechazar(estado: EstadoAgente) -> dict[str, Any]:
        return {
            "estado": "rechazado_por_revisor",
            "traza": [*estado.get("traza", []), {"nodo": "informe", "estado": "omitido"}],
        }

    def ruta_revision(estado: EstadoAgente) -> str:
        if estado.get("decision") == "aprobar":
            return "generar_informe"
        if estado.get("decision") == "corregir_especie":
            return "pronosticar"
        return "rechazar"

    grafo = StateGraph(EstadoAgente)
    grafo.add_node("clasificar_especie", clasificar)
    grafo.add_node("pronosticar", pronosticar)
    grafo.add_node("monitorear", monitorear)
    grafo.add_node("consultar_fichas", recuperar)
    grafo.add_node("validar_incertidumbre", evaluar_incertidumbre)
    grafo.add_node("revision_especialista", revision_humana)
    grafo.add_node("generar_informe", generar_informe)
    grafo.add_node("rechazar", rechazar)
    grafo.add_edge(START, "clasificar_especie")
    grafo.add_edge("clasificar_especie", "pronosticar")
    grafo.add_edge("pronosticar", "monitorear")
    grafo.add_edge("monitorear", "consultar_fichas")
    grafo.add_edge("consultar_fichas", "validar_incertidumbre")
    grafo.add_edge("validar_incertidumbre", "revision_especialista")
    grafo.add_conditional_edges(
        "revision_especialista",
        ruta_revision,
        {
            "generar_informe": "generar_informe",
            "pronosticar": "pronosticar",
            "rechazar": "rechazar",
        },
    )
    grafo.add_edge("generar_informe", END)
    grafo.add_edge("rechazar", END)
    return grafo.compile(checkpointer=checkpointer or InMemorySaver())


def crear_agente_local(
    retriever: HybridRetriever, *, checkpointer: Any | None = None
):
    """Crea el grafo con los servicios locales y catálogo configurado."""
    return crear_grafo_agente(
        herramientas_por_defecto(retriever), checkpointer=checkpointer
    )
