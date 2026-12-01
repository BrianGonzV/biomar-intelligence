from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from src.agents.graph import crear_grafo_agente


def _dependencias(
    *,
    especie_vision="POTA",
    error_pronostico=None,
    resultado_monitoreo=None,
):
    observadas = {"pronosticos": [], "informes_monitoreo": [], "busquedas": []}

    def identificar(_imagen):
        return {"estado": "ok", "especie": especie_vision, "confianza_calibrada": 0.95}

    def pronosticar(especie, mes, puerto):
        observadas["pronosticos"].append((especie, mes, puerto))
        if error_pronostico:
            raise error_pronostico
        return {
            "estado": "estimado",
            "especie": especie,
            "valor": 15.0,
            "intervalo_90": [10.0, 20.0],
        }

    def buscar(especie):
        observadas["busquedas"].append(especie)
        return {
            "sin_respaldo": False,
            "results": [{"chunk_id": "c1", "doc_id": "d1", "page_number": 2}],
        }

    def monitorear(inicio, fin, puerto, especie):
        observadas["informes_monitoreo"].append((inicio, fin, puerto, especie))
        if resultado_monitoreo is not None:
            return resultado_monitoreo
        return {"toneladas": 12.0, "referencia_anual": 10.0}

    return (
        {
            "identificar_especie": identificar,
            "pronosticar_desembarque": pronosticar,
            "buscar_ficha_especie": buscar,
            "generar_reporte_monitoreo": monitorear,
        },
        observadas,
    )


def _config(thread_id):
    return {"configurable": {"thread_id": thread_id}}


def _arrancar(grafo, *, thread_id="test", imagen=b"contenido"):
    return grafo.invoke(
        {
            "imagen": imagen,
            "especie_solicitada": None,
            "puerto": "DPA PAITA",
            "mes": "2025-10",
        },
        _config(thread_id),
    )


def test_grafo_ejecuta_cuatro_herramientas_y_espera_aprobacion_humana():
    dependencias, observadas = _dependencias()
    grafo = crear_grafo_agente(dependencias, checkpointer=InMemorySaver())

    pendiente = _arrancar(grafo)

    pausa = pendiente["__interrupt__"][0].value
    assert pausa["especie"] == "POTA"
    assert "imagen" not in pausa
    assert [x["nombre"] for x in pendiente["llamadas_herramientas"]] == [
        "identificar_especie",
        "pronosticar_desembarque",
        "generar_reporte_monitoreo",
        "buscar_ficha_especie",
    ]
    assert observadas["pronosticos"] == [("POTA", "2025-10", "DPA PAITA")]

    aprobado = grafo.invoke(
        Command(resume={"accion": "aprobar"}), _config("test")
    )

    assert aprobado["estado"] == "aprobado"
    assert aprobado["informe"]["decision_humana"] == "aprobar"
    assert aprobado["informe"]["especie"] == "POTA"


def test_grafo_termina_sin_informe_si_revisor_rechaza():
    dependencias, _ = _dependencias()
    grafo = crear_grafo_agente(dependencias, checkpointer=InMemorySaver())
    _arrancar(grafo, thread_id="rechazo")

    rechazado = grafo.invoke(
        Command(resume={"accion": "rechazar"}), _config("rechazo")
    )

    assert rechazado["estado"] == "rechazado_por_revisor"
    assert "informe" not in rechazado


def test_correccion_humana_recalcula_pronostico_y_requiere_aprobacion():
    dependencias, observadas = _dependencias(especie_vision="JUREL")
    grafo = crear_grafo_agente(dependencias, checkpointer=InMemorySaver())
    _arrancar(grafo, thread_id="correccion")

    segunda_revision = grafo.invoke(
        Command(
            resume={"accion": "corregir_especie", "especie": "POTA"}
        ),
        _config("correccion"),
    )

    assert segunda_revision["__interrupt__"][0].value["especie"] == "POTA"
    assert observadas["pronosticos"] == [
        ("JUREL", "2025-10", "DPA PAITA"),
        ("POTA", "2025-10", "DPA PAITA"),
    ]

    aprobado = grafo.invoke(
        Command(resume={"accion": "aprobar"}), _config("correccion")
    )
    assert aprobado["informe"]["origen_especie"] == "correccion_humana"
    assert aprobado["informe"]["especie"] == "POTA"


def test_error_de_herramienta_se_registra_y_no_se_oculta():
    dependencias, _ = _dependencias(error_pronostico=FileNotFoundError("modelo ausente"))
    grafo = crear_grafo_agente(dependencias, checkpointer=InMemorySaver())
    _arrancar(grafo, thread_id="error")

    aprobado = grafo.invoke(
        Command(resume={"accion": "aprobar"}), _config("error")
    )

    assert aprobado["estado"] == "aprobado"
    assert aprobado["informe"]["errores"] == [
        {
            "herramienta": "pronosticar_desembarque",
            "tipo": "FileNotFoundError",
            "mensaje": "modelo ausente",
        }
    ]
    assert aprobado["informe"]["pronostico"]["estado"] == "error"


def test_grafo_normaliza_id_de_vision_antes_de_invocar_herramientas():
    dependencias, observadas = _dependencias(especie_vision="CONCHA_DE_ABANICO")
    grafo = crear_grafo_agente(dependencias, checkpointer=InMemorySaver())

    pendiente = _arrancar(grafo, thread_id="concha")

    assert observadas["pronosticos"] == [
        ("CONCHA DE ABANICO", "2025-10", "DPA PAITA")
    ]
    assert observadas["informes_monitoreo"] == [
        ("2025-10", "2025-10", "DPA PAITA", "CONCHA DE ABANICO")
    ]
    assert observadas["busquedas"] == ["CONCHA DE ABANICO"]
    assert pendiente["__interrupt__"][0].value["especie"] == "CONCHA_DE_ABANICO"


def test_grafo_expone_falta_de_datos_de_monitoreo_en_revision_humana():
    dependencias, _ = _dependencias(
        resultado_monitoreo={
            "toneladas": None,
            "observaciones": [{"mes": "2025-10", "toneladas": None}],
        }
    )
    grafo = crear_grafo_agente(dependencias, checkpointer=InMemorySaver())

    pendiente = _arrancar(grafo, thread_id="sin-datos-monitoreo")

    incertidumbres = pendiente["__interrupt__"][0].value["incertidumbres"]
    assert "El monitoreo no encontró toneladas observadas para el periodo." in incertidumbres


def test_grafo_advierte_meses_sin_datos_en_monitoreo_parcial():
    dependencias, _ = _dependencias(
        resultado_monitoreo={
            "toneladas": 12.0,
            "observaciones": [
                {"mes": "2025-09", "toneladas": 12.0},
                {"mes": "2025-10", "toneladas": None},
            ],
        }
    )
    grafo = crear_grafo_agente(dependencias, checkpointer=InMemorySaver())

    pendiente = _arrancar(grafo, thread_id="datos-parciales")

    incertidumbres = pendiente["__interrupt__"][0].value["incertidumbres"]
    assert "El monitoreo tiene meses sin datos observados." in incertidumbres
