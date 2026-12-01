<<<<<<< HEAD
"""Grafo LangGraph para los escenarios 1-3 con revisión humana obligatoria."""

from __future__ import annotations

import base64
import binascii
import hashlib
from datetime import UTC, datetime
from typing import Any, Literal, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from src.agents.tools import crear_herramientas

ESPECIES_UI = {
    "CONCHA_DE_ABANICO",
    "JUREL",
    "MERLUZA",
    "NO_IDENTIFICABLE",
    "POTA",
}
NOMBRES_ESPECIES = {
    "CONCHA_DE_ABANICO": "concha de abanico",
    "JUREL": "jurel",
    "MERLUZA": "merluza",
    "NO_IDENTIFICABLE": "",
    "POTA": "pota",
}


class AgentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario: Literal["escenario_1", "escenario_2", "escenario_3"]
    species: str | None = Field(default=None, max_length=100)
    month: str | None = Field(default=None, pattern=r"^20[0-9]{2}-(0[1-9]|1[0-2])$")
    port: str | None = Field(default=None, max_length=100)
    image_base64: str | None = Field(default=None, max_length=28_000_000)
    image_mime: Literal["image/jpeg", "image/png", "image/webp"] | None = None
    question: str = Field(default="", max_length=2000)

    @model_validator(mode="after")
    def validar_requisitos(self):
        if self.scenario in {"escenario_1", "escenario_3"} and not self.image_base64:
            raise ValueError("Este escenario requiere una imagen.")
        if self.scenario in {"escenario_2", "escenario_3"} and not self.month:
            raise ValueError("Este escenario requiere el mes de consulta.")
        if self.scenario == "escenario_2" and not self.species:
            raise ValueError("El escenario 2 requiere una especie.")
        if self.species and self.species not in ESPECIES_UI:
            raise ValueError("Especie fuera de las clases declaradas para el piloto.")
        return self


class HumanDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Literal["approve", "correct", "reject"]
    corrected_species: str | None = None
    note: str = Field(default="", max_length=1000)

    @model_validator(mode="after")
    def validar_correccion(self):
        if self.action == "correct" and not self.corrected_species:
            raise ValueError("La corrección requiere una especie.")
        return self


class AgentState(TypedDict, total=False):
    request: dict[str, Any]
    species: str | None
    vision: dict[str, Any]
    forecast: dict[str, Any]
    monitoring: dict[str, Any]
    retrieval: dict[str, Any]
    answer: dict[str, Any]
    report: dict[str, Any]
    status: str
    errors: list[str]
    uncertainties: list[str]
    trace: list[str]
    tool_invocations: list[dict[str, Any]]
    human_decision: dict[str, Any]
    review_count: int


def _dump(result: Any) -> dict[str, Any]:
    if hasattr(result, "model_dump"):
        return result.model_dump(mode="json")
    if isinstance(result, dict):
        return result
    raise TypeError("La herramienta no devolvió un resultado serializable.")


def _append_unique(values: list[str], value: str) -> list[str]:
    return values if value in values else [*values, value]


def create_agent_graph(
    tool_overrides: dict[str, Any] | None = None,
    *,
    checkpointer: Any | None = None,
):
    tools = crear_herramientas()
    if tool_overrides:
        tools.update(tool_overrides)
    workflow = StateGraph(AgentState)

    def validate_request(state: AgentState) -> dict[str, Any]:
        try:
            request = AgentRequest.model_validate(state.get("request", {}))
        except ValidationError as exc:
            sanitized = dict(state.get("request", {}))
            sanitized.pop("image_base64", None)
            return {
                "request": sanitized,
                "status": "invalid_request",
                "errors": [str(exc)],
                "trace": ["validate_request"],
            }
        return {
            "request": request.model_dump(mode="json"),
            "species": request.species,
            "status": "running",
            "errors": [],
            "uncertainties": [],
            "trace": ["validate_request"],
            "tool_invocations": [],
            "review_count": 0,
        }

    def identify(state: AgentState) -> dict[str, Any]:
        request = state["request"]
        invocation = {
            "name": "identificar_especie",
            "arguments": {"mime_type": request.get("image_mime")},
        }
        errors = list(state.get("errors", []))
        uncertainties = list(state.get("uncertainties", []))
        try:
            image = base64.b64decode(request["image_base64"], validate=True)
            invocation["arguments"]["image_sha256"] = hashlib.sha256(image).hexdigest()
            result = _dump(tools["identificar_especie"](image, request.get("image_mime")))
            invocation["status"] = "ok"
        except (
            binascii.Error,
            UnicodeError,
            ValueError,
            RuntimeError,
            OSError,
            ImportError,
            TimeoutError,
            TypeError,
        ) as exc:
            result = {
                "estado": "error_inferencia",
                "especie": None,
                "advertencias": [f"{type(exc).__name__}: {exc}"],
            }
            invocation.update(status="error", error=type(exc).__name__)
            errors.append(f"Identificación visual fallida: {type(exc).__name__}.")
            uncertainties = _append_unique(uncertainties, "vision_no_disponible")
        sanitized_request = dict(request)
        sanitized_request.pop("image_base64", None)
        species = result.get("especie") if result.get("estado") == "ok" else None
        if not species:
            uncertainties = _append_unique(
                uncertainties, "la imagen no produjo una especie confiable"
            )
        return {
            "request": sanitized_request,
            "vision": result,
            "species": species,
            "errors": errors,
            "uncertainties": uncertainties,
            "tool_invocations": [*state.get("tool_invocations", []), invocation],
            "trace": [*state.get("trace", []), "identify"],
        }

    def forecast(state: AgentState) -> dict[str, Any]:
        request = state["request"]
        species = state.get("species") or request.get("species")
        if not species or species == "NO_IDENTIFICABLE":
            return {
                "forecast": {"estado": "no_aplica", "especie": species},
                "uncertainties": _append_unique(
                    list(state.get("uncertainties", [])), "pronostico_no_aplicable"
                ),
                "trace": [*state.get("trace", []), "forecast_skipped"],
            }
        invocation = {
            "name": "pronosticar_desembarque",
            "arguments": {
                "especie": species,
                "mes": request["month"],
                "puerto": request.get("port"),
            },
        }
        errors = list(state.get("errors", []))
        uncertainties = list(state.get("uncertainties", []))
        try:
            result = _dump(
                tools["pronosticar_desembarque"](
                    species, request["month"], request.get("port")
                )
            )
            invocation["status"] = result.get("estado", "ok")
        except (ValueError, RuntimeError, OSError, ImportError, TimeoutError, TypeError) as exc:
            result = {"estado": "error", "advertencias": [type(exc).__name__]}
            invocation.update(status="error", error=type(exc).__name__)
            errors.append(f"Pronóstico fallido: {type(exc).__name__}.")
        if result.get("estado") != "estimado":
            uncertainties = _append_unique(
                uncertainties, f"pronostico_{result.get('estado', 'desconocido')}"
            )
        if result.get("advertencias"):
            uncertainties = _append_unique(uncertainties, "pronostico_con_advertencias")
        return {
            "forecast": result,
            "errors": errors,
            "uncertainties": uncertainties,
            "tool_invocations": [*state.get("tool_invocations", []), invocation],
            "trace": [*state.get("trace", []), "forecast"],
        }

    def monitor(state: AgentState) -> dict[str, Any]:
        request = state["request"]
        month = request.get("month")
        if not month:
            return {"monitoring": None, "trace": [*state.get("trace", []), "monitor_skipped"]}
        period = {
            "inicio": month,
            "fin": month,
            "especie": state.get("species") or request.get("species"),
            "puerto": request.get("port"),
        }
        invocation = {
            "name": "generar_reporte_monitoreo",
            "arguments": period,
        }
        errors = list(state.get("errors", []))
        uncertainties = list(state.get("uncertainties", []))
        try:
            result = _dump(tools["generar_reporte_monitoreo"](period))
            invocation["status"] = "ok"
            if result.get("advertencias"):
                uncertainties = _append_unique(
                    uncertainties, "monitoreo_con_advertencias"
                )
        except (ValueError, RuntimeError, OSError, ImportError, TimeoutError, TypeError) as exc:
            result = {"estado": "error", "advertencias": [type(exc).__name__]}
            invocation.update(status="error", error=type(exc).__name__)
            errors.append(f"Monitoreo fallido: {type(exc).__name__}.")
            uncertainties = _append_unique(uncertainties, "monitoreo_no_disponible")
        return {
            "monitoring": result,
            "errors": errors,
            "uncertainties": uncertainties,
            "tool_invocations": [*state.get("tool_invocations", []), invocation],
            "trace": [*state.get("trace", []), "monitor"],
        }

    def retrieve(state: AgentState) -> dict[str, Any]:
        request = state["request"]
        species = state.get("species") or request.get("species")
        species_name = NOMBRES_ESPECIES.get(species or "", "")
        question = request.get("question", "")
        query = " ".join(
            part
            for part in (
                f"Especie: {species_name}" if species_name else "",
                question
                or (
                    f"Ficha científica y características de {species_name}"
                    if species_name
                    else "Identificación de especies marinas del norte del Perú"
                ),
            )
            if part
        )
        invocation = {
            "name": "buscar_ficha_especie",
            "arguments": {"query": query, "species": species},
        }
        errors = list(state.get("errors", []))
        uncertainties = list(state.get("uncertainties", []))
        try:
            result = _dump(tools["buscar_ficha_especie"](query, species))
            invocation["status"] = "ok"
        except (ValueError, RuntimeError, OSError, ImportError, TimeoutError, TypeError) as exc:
            result = {
                "results": [],
                "sin_respaldo": True,
                "reason": f"{type(exc).__name__}",
            }
            invocation.update(status="error", error=type(exc).__name__)
            errors.append(f"Búsqueda documental fallida: {type(exc).__name__}.")
        if result.get("sin_respaldo") or not result.get("results"):
            uncertainties = _append_unique(uncertainties, "sin_respaldo_documental")
        return {
            "retrieval": result,
            "errors": errors,
            "uncertainties": uncertainties,
            "tool_invocations": [*state.get("tool_invocations", []), invocation],
            "trace": [*state.get("trace", []), "retrieve"],
        }

    def synthesize(state: AgentState) -> dict[str, Any]:
        request = state["request"]
        docs = state.get("retrieval", {}).get("results", [])
        question = request.get("question") or (
            f"Resume la evidencia disponible sobre {state.get('species')}."
        )
        if not docs:
            return {
                "answer": {
                    "answer": "No hay evidencia documental suficiente.",
                    "sin_respaldo": True,
                    "citations": [],
                    "uncertainty": "sin_respaldo_documental",
                    "llm_status": "not_used",
                },
                "trace": [*state.get("trace", []), "synthesize"],
            }
        try:
            answer = _dump(tools["responder_con_rag"](question, docs))
            answer["llm_status"] = "available"
        except (RuntimeError, ValueError, ImportError, OSError, TimeoutError, ConnectionError) as exc:
            answer = {
                "answer": "Proveedor LLM no disponible; revise los pasajes citados antes de responder.",
                "sin_respaldo": False,
                "citations": [],
                "uncertainty": f"llm_unavailable:{type(exc).__name__}",
                "llm_status": "unavailable",
            }
        return {
            "answer": answer,
            "uncertainties": (
                _append_unique(list(state.get("uncertainties", [])), answer["uncertainty"])
                if answer.get("uncertainty")
                else list(state.get("uncertainties", []))
            ),
            "trace": [*state.get("trace", []), "synthesize"],
        }

    def human_review(state: AgentState) -> dict[str, Any]:
        review_count = state.get("review_count", 0)
        options = ["approve", "reject"] if review_count else ["approve", "correct", "reject"]
        decision_data = interrupt(
            {
                "type": "human_review",
                "scenario": state.get("request", {}).get("scenario"),
                "species": state.get("species"),
                "vision": state.get("vision"),
                "forecast": state.get("forecast"),
                "monitoring": state.get("monitoring"),
                "retrieval": state.get("retrieval"),
                "answer": state.get("answer"),
                "uncertainties": state.get("uncertainties", []),
                "errors": state.get("errors", []),
                "allowed_actions": options,
            }
        )
        try:
            decision = HumanDecision.model_validate(decision_data)
        except ValidationError as exc:
            return {
                "status": "invalid_decision",
                "errors": [*state.get("errors", []), str(exc)],
                "trace": [*state.get("trace", []), "human_review"],
            }
        if decision.action not in options:
            return {
                "status": "invalid_decision",
                "errors": [
                    *state.get("errors", []),
                    f"Acción no permitida después de revisión: {decision.action}.",
                ],
                "trace": [*state.get("trace", []), "human_review"],
            }
        if decision.action == "correct":
            if decision.corrected_species not in ESPECIES_UI - {"NO_IDENTIFICABLE"}:
                return {
                    "status": "invalid_decision",
                    "errors": [
                        *state.get("errors", []),
                        "La corrección no corresponde a una especie del piloto.",
                    ],
                    "trace": [*state.get("trace", []), "human_review"],
                }
            request = dict(state["request"])
            request["species"] = decision.corrected_species
            return {
                "request": request,
                "species": decision.corrected_species,
                "review_count": review_count + 1,
                "human_decision": decision.model_dump(mode="json"),
                "status": "correction_applied",
                "trace": [*state.get("trace", []), "human_correction"],
            }
        status = "approved" if decision.action == "approve" else "rejected"
        return {
            "human_decision": decision.model_dump(mode="json"),
            "review_count": review_count + 1,
            "status": status,
            "trace": [*state.get("trace", []), "human_review"],
        }

    def create_report(state: AgentState) -> dict[str, Any]:
        if state.get("status") != "approved":
            return {
                "status": "report_blocked",
                "errors": [*state.get("errors", []), "El informe requiere aprobación humana."],
                "trace": [*state.get("trace", []), "create_report_blocked"],
            }
        report = {
            "generated_at": datetime.now(UTC).isoformat(),
            "scenario": state["request"]["scenario"],
            "species": state.get("species"),
            "vision": state.get("vision"),
            "forecast": state.get("forecast"),
            "monitoring": state.get("monitoring"),
            "answer": state.get("answer"),
            "citations": state.get("retrieval", {}).get("results", []),
            "uncertainties": state.get("uncertainties", []),
            "errors": state.get("errors", []),
            "human_decision": state.get("human_decision"),
            "tool_invocations": state.get("tool_invocations", []),
            "disclaimer": "Resultado experimental; no sustituye evaluación de especialista.",
        }
        return {
            "report": report,
            "trace": [*state.get("trace", []), "create_report"],
        }

    def after_validation(state: AgentState) -> str:
        if state.get("status") == "invalid_request":
            return "end"
        scenario = state["request"]["scenario"]
        if scenario in {"escenario_1", "escenario_3"}:
            return "identify"
        return "forecast"

    def after_identification(state: AgentState) -> str:
        if state["request"]["scenario"] == "escenario_3" and state.get("species"):
            return "forecast"
        return "retrieve"

    def after_review(state: AgentState) -> str:
        if state.get("status") in {"rejected", "invalid_decision"}:
            return "end"
        if state.get("status") == "correction_applied":
            if state["request"].get("month"):
                return "forecast"
            return "retrieve"
        return "create_report"

    workflow.add_node("validate_request", validate_request)
    workflow.add_node("identify", identify)
    workflow.add_node("forecast", forecast)
    workflow.add_node("monitor", monitor)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("synthesize", synthesize)
    workflow.add_node("human_review", human_review)
    workflow.add_node("create_report", create_report)
    workflow.add_edge(START, "validate_request")
    workflow.add_conditional_edges(
        "validate_request",
        after_validation,
        {"end": END, "identify": "identify", "forecast": "forecast"},
    )
    workflow.add_conditional_edges(
        "identify", after_identification, {"forecast": "forecast", "retrieve": "retrieve"}
    )
    workflow.add_edge("forecast", "monitor")
    workflow.add_edge("monitor", "retrieve")
    workflow.add_edge("retrieve", "synthesize")
    workflow.add_edge("synthesize", "human_review")
    workflow.add_conditional_edges(
        "human_review",
        after_review,
        {
            "end": END,
            "forecast": "forecast",
            "retrieve": "retrieve",
            "create_report": "create_report",
        },
    )
    workflow.add_edge("create_report", END)
    return workflow.compile(checkpointer=checkpointer or InMemorySaver())


_checkpointer = InMemorySaver()
agent_graph = create_agent_graph(checkpointer=_checkpointer)


def start_agent(request: dict[str, Any], thread_id: str):
    return agent_graph.invoke(
        {"request": request},
        config={"configurable": {"thread_id": thread_id}},
    )


def resume_agent(thread_id: str, decision: dict[str, Any]):
    return agent_graph.invoke(
        Command(resume=decision),
        config={"configurable": {"thread_id": thread_id}},
    )


def clear_agent(thread_id: str) -> None:
    _checkpointer.delete_thread(thread_id)
=======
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
>>>>>>> c0ace0b (etapa 4)
