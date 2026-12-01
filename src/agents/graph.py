"""Grafo LangGraph para los escenarios 1-3 con revisión humana obligatoria."""

from __future__ import annotations

import base64
import binascii
import hashlib
from collections.abc import Callable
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
    assistant_response: dict[str, Any] | None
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
    response_generator: Callable[..., Any] | None = None,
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
        retrieval = state.get("retrieval", {})
        evidence_approved = (
            retrieval.get("threshold_calibrated") is True
            and not retrieval.get("sin_respaldo", True)
        )
        computed_context = {
            "especie": state.get("species") or state.get("request", {}).get("species"),
            "vision": state.get("vision"),
            "pronostico": state.get("forecast"),
            "monitoreo": state.get("monitoring"),
        }
        question = state.get("request", {}).get("question", "")
        invocation = {
            "name": "generar_respuesta_gemini",
            "arguments": {
                "question_length": len(question),
                "documents_sent": len(retrieval.get("results", []))
                if evidence_approved
                else 0,
                "evidence_approved": evidence_approved,
            },
        }
        try:
            if response_generator is None:
                from src.rag.chatbot import generar_respuesta

                generator = generar_respuesta
            else:
                generator = response_generator
            response = generator(
                question,
                computed_context=computed_context,
                retrieved_documents=retrieval.get("results", []),
                evidence_approved=evidence_approved,
                history=[],
            )
            response_data = _dump(response)
        except (
            ImportError,
            OSError,
            RuntimeError,
            TimeoutError,
            ConnectionError,
            TypeError,
            ValueError,
        ) as exc:
            invocation.update(status="error", error=type(exc).__name__)
            return {
                "status": "llm_unavailable",
                "errors": [
                    *state.get("errors", []),
                    f"Síntesis Gemini fallida: {type(exc).__name__}.",
                ],
                "tool_invocations": [
                    *state.get("tool_invocations", []),
                    invocation,
                ],
                "trace": [*state.get("trace", []), "synthesize"],
            }
        invocation["status"] = "ok"
        return {
            "assistant_response": response_data,
            "tool_invocations": [*state.get("tool_invocations", []), invocation],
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
                "assistant_response": state.get("assistant_response"),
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
                "assistant_response": None,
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
            "retrieval": state.get("retrieval"),
            "assistant_response": state.get("assistant_response"),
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
