import base64
from io import BytesIO

from docx import Document
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from src.agents.graph import create_agent_graph
from src.agents.report import generar_reporte_docx


def _tools(*, species="POTA", documents=True):
    forecast_calls = []
    search_result = (
        {
            "results": [
                {
                    "chunk_id": "c1",
                    "doc_id": "doc1",
                    "page_number": 1,
                    "content": "Dosidicus gigas es la pota.",
                    "quote": "Dosidicus gigas",
                }
            ],
            "sin_respaldo": False,
            "threshold_calibrated": True,
        }
        if documents
        else {
            "results": [],
            "sin_respaldo": True,
            "reason": "evidencia_insuficiente",
            "threshold_calibrated": True,
        }
    )
    return {
        "identificar_especie": lambda image, mime: {
            "estado": "ok",
            "especie": species,
            "confianza_calibrada": 0.82,
            "advertencias": [],
        },
        "pronosticar_desembarque": lambda item, month, port: (
            forecast_calls.append(item)
            or {
                "estado": "estimado",
                "especie": item,
                "mes": month,
                "valor": 10.0,
                "advertencias": [],
            }
        ),
        "generar_reporte_monitoreo": lambda period: {
            "toneladas": 10.0,
            "advertencias": [],
        },
        "buscar_ficha_especie": lambda query, species: search_result,
        "_forecast_calls": forecast_calls,
    }


def _chat_response(
    question,
    *,
    computed_context,
    retrieved_documents,
    evidence_approved,
    history,
):
    return {
        "respuesta": "Resumen experimental pendiente de revisión humana.",
        "especie_probable": computed_context.get("especie"),
        "confianza": None,
        "volumen_proyectado": None,
        "referencias_cientificas": [],
        "observaciones": [],
        "preguntas_aclaracion": [],
        "sin_respaldo_documental": not evidence_approved,
        "revision": "Pendiente de revisión humana.",
    }


def _run(graph, request, thread="test-thread"):
    return graph.invoke(
        {"request": request},
        config={"configurable": {"thread_id": thread}},
    )


def test_scenario_three_calls_all_four_tools_and_requires_human_approval():
    tools = _tools()
    graph = create_agent_graph(
        tools,
        checkpointer=InMemorySaver(),
        response_generator=_chat_response,
    )
    request = {
        "scenario": "escenario_3",
        "month": "2026-07",
        "image_base64": base64.b64encode(b"image-bytes").decode("ascii"),
        "image_mime": "image/png",
    }

    pending = _run(graph, request)

    assert [call["name"] for call in pending["tool_invocations"][:4]] == [
        "identificar_especie",
        "pronosticar_desembarque",
        "generar_reporte_monitoreo",
        "buscar_ficha_especie",
    ]
    assert pending["tool_invocations"][-1]["name"] == "generar_respuesta_gemini"
    assert "image_base64" not in pending["request"]
    assert pending["tool_invocations"][3]["arguments"]["query"].startswith(
        "Especie: pota"
    )
    assert pending["retrieval"]["results"]
    assert "answer" not in pending
    assert pending["assistant_response"]["respuesta"].startswith("Resumen")
    assert "synthesize" in pending["trace"]
    assert pending["__interrupt__"][0].value["type"] == "human_review"
    assert "answer" not in pending["__interrupt__"][0].value
    assert pending["__interrupt__"][0].value["assistant_response"] == pending[
        "assistant_response"
    ]
    assert pending["status"] == "running"

    approved = graph.invoke(
        Command(resume={"action": "approve", "note": "Revisado"}),
        config={"configurable": {"thread_id": "test-thread"}},
    )

    assert approved["status"] == "approved"
    assert approved["report"]["human_decision"]["action"] == "approve"
    assert approved["report"]["assistant_response"]["respuesta"].startswith("Resumen")


def test_human_correction_recomputes_forecast_before_second_approval():
    tools = _tools()
    graph = create_agent_graph(
        tools,
        checkpointer=InMemorySaver(),
        response_generator=_chat_response,
    )
    thread = "correction-thread"
    _run(
        graph,
        {
            "scenario": "escenario_2",
            "species": "POTA",
            "month": "2026-07",
        },
        thread,
    )
    corrected = graph.invoke(
        Command(resume={"action": "correct", "corrected_species": "MERLUZA"}),
        config={"configurable": {"thread_id": thread}},
    )

    assert corrected["species"] == "MERLUZA"
    assert corrected["__interrupt__"][0].value["allowed_actions"] == [
        "approve",
        "reject",
    ]
    assert tools["_forecast_calls"] == ["POTA", "MERLUZA"]


def test_invalid_request_stops_without_tool_calls():
    graph = create_agent_graph(
        _tools(),
        checkpointer=InMemorySaver(),
        response_generator=_chat_response,
    )
    result = _run(
        graph,
        {"scenario": "escenario_2", "species": "POTA", "month": "July"},
    )

    assert result["status"] == "invalid_request"
    assert not result.get("tool_invocations")
    assert not result.get("__interrupt__")


def test_retrieval_ablation_is_reported_as_unanswered_evidence():
    graph = create_agent_graph(
        _tools(documents=False),
        checkpointer=InMemorySaver(),
        response_generator=_chat_response,
    )
    pending = _run(
        graph,
        {"scenario": "escenario_2", "species": "POTA", "month": "2026-07"},
        "ablation-thread",
    )

    assert "sin_respaldo_documental" in pending["uncertainties"]
    assert pending["retrieval"]["sin_respaldo"]
    assert pending["assistant_response"]["sin_respaldo_documental"]
    assert "answer" not in pending


def test_agent_keeps_human_review_available_when_gemini_is_unconfigured():
    def fail_generation(*args, **kwargs):
        raise RuntimeError("missing key")

    graph = create_agent_graph(
        _tools(),
        checkpointer=InMemorySaver(),
        response_generator=fail_generation,
    )
    pending = _run(
        graph,
        {"scenario": "escenario_2", "species": "POTA", "month": "2026-07"},
        "gemini-error-thread",
    )

    assert pending["status"] == "llm_unavailable"
    assert not pending.get("assistant_response")
    assert any("Síntesis Gemini fallida" in item for item in pending["errors"])
    assert pending["__interrupt__"][0].value["type"] == "human_review"


def test_docx_export_requires_approval_and_contains_audit_sections():
    report = {
        "human_decision": {"action": "approve", "note": "revisado"},
        "scenario": "escenario_2",
        "species": "POTA",
        "forecast": {"estado": "estimado", "valor": 10.0},
        "citations": [
            {
                "doc_id": "doc1",
                "page_number": 2,
                "chunk_id": "c1",
                "content": "Evidencia recuperada de prueba.",
            }
        ],
        "assistant_response": {
            "respuesta": "Resumen respaldado por la evidencia.",
            "observaciones": [],
            "preguntas_aclaracion": [],
            "revision": "Pendiente de revisión humana.",
        },
        "tool_invocations": [{"name": "pronosticar_desembarque", "status": "ok"}],
    }

    document = Document(BytesIO(generar_reporte_docx(report)))
    text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    text += "\n" + "\n".join(
        cell.text
        for table in document.tables
        for row in table.rows
        for cell in row.cells
    )

    assert "BioMar Intelligence" in text
    assert "Evidencia recuperada de prueba." in text
    assert "Revisión humana" in text
    assert "Resumen respaldado por la evidencia." in text
    assert "Síntesis Gemini" in text
    assert "Herramientas ejecutadas" in text


def test_docx_export_rejects_unapproved_report():
    try:
        generar_reporte_docx({"human_decision": {"action": "reject"}})
    except ValueError as exc:
        assert "aprobación humana" in str(exc)
    else:
        raise AssertionError("El informe sin aprobación debió rechazarse.")
