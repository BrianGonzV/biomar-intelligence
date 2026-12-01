"""Exportación DOCX del resultado auditado y aprobado por una persona."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


def _mapa_estatico(report: dict[str, Any]) -> tuple[bytes | None, str]:
    from src.data.monitoreo import AGREGADOS
    from src.geo.loaders import LIMITE_PIURA, cargar_puertos
    from src.geo.maps import mapa_puertos_png

    month = (report.get("forecast") or {}).get("mes")
    if not month or not AGREGADOS.is_file():
        return None, "No hay mes de pronóstico o agregado geográfico local disponible."
    import pandas as pd

    datos = pd.read_parquet(AGREGADOS)
    if datos.empty:
        return None, "El agregado geográfico no contiene observaciones."
    fecha = datos.fecha.dt.strftime("%Y-%m")
    filtro = (report.get("monitoring") or {}).get("filtros", {})
    mask = fecha.eq(month)
    if filtro.get("especie"):
        mask &= datos.especie.eq(filtro["especie"])
    observados = (
        datos.loc[mask].groupby("puerto").toneladas.sum(min_count=1).dropna()
    )
    if filtro.get("puerto"):
        observados = observados.loc[observados.index == filtro["puerto"]]
    puertos = cargar_puertos()
    puntos = puertos.merge(observados.rename("TMB"), on="puerto")
    if puntos.empty:
        return None, f"No hay puntos cartografiables para {month}."
    return mapa_puertos_png(
        puntos, LIMITE_PIURA if Path(LIMITE_PIURA).is_file() else None
    ), f"Observaciones por puerto para {month}; no representa el pronóstico regional."


def generar_reporte_docx(report: dict[str, Any]) -> bytes:
    if report.get("human_decision", {}).get("action") != "approve":
        raise ValueError("Solo se exportan informes con aprobación humana.")

    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    document.styles["Normal"].font.name = "Arial"
    document.styles["Normal"].font.size = Pt(10)

    title = document.add_heading("BioMar Intelligence", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle = document.add_paragraph("Informe experimental de apoyo a la decisión")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.add_paragraph(f"Generado: {report.get('generated_at', 'sin fecha')}")
    document.add_paragraph(f"Escenario: {report.get('scenario', 'no especificado')}")
    document.add_paragraph(f"Especie: {report.get('species') or 'no identificada'}")

    document.add_heading("Clasificación visual", level=1)
    vision = report.get("vision") or {}
    if vision:
        document.add_paragraph(
            f"Estado: {vision.get('estado', 'no disponible')}; "
            f"confianza: {vision.get('confianza_calibrada', 'no disponible')}."
        )
        for warning in vision.get("advertencias", []):
            document.add_paragraph(str(warning), style="List Bullet")
    else:
        document.add_paragraph("Este escenario no ejecutó clasificación visual.")

    document.add_heading("Pronóstico", level=1)
    forecast = report.get("forecast") or {}
    if forecast:
        rows = [
            ("Estado", forecast.get("estado")),
            ("Mes", forecast.get("mes")),
            ("Desembarque regional (TMB)", forecast.get("valor")),
            ("Intervalo 80 %", forecast.get("intervalo_80")),
            ("Intervalo 90 %", forecast.get("intervalo_90")),
            ("Baseline (TMB)", forecast.get("baseline")),
            ("Puerto consultado", forecast.get("puerto_consultado")),
        ]
        table = document.add_table(rows=0, cols=2)
        table.style = "Light Shading Accent 1"
        for label, value in rows:
            cells = table.add_row().cells
            cells[0].text = str(label)
            cells[1].text = str(value if value is not None else "no disponible")
        for warning in forecast.get("advertencias", []):
            document.add_paragraph(str(warning), style="List Bullet")
    else:
        document.add_paragraph("Este escenario no ejecutó el pronóstico.")

    document.add_heading("Monitoreo", level=1)
    monitoring = report.get("monitoring") or {}
    if monitoring:
        document.add_paragraph(
            f"Observado: {monitoring.get('toneladas', 'no disponible')} TMB; "
            f"referencia anual: {monitoring.get('referencia_anual', 'no disponible')} TMB; "
            f"variación: {monitoring.get('variacion_pct', 'no disponible')} %."
        )
        for warning in monitoring.get("advertencias", []):
            document.add_paragraph(str(warning), style="List Bullet")
    else:
        document.add_paragraph("No se generó un reporte de monitoreo.")

    document.add_heading("Evidencia documental", level=1)
    retrieval = report.get("retrieval") or {}
    if retrieval.get("sin_respaldo"):
        document.add_paragraph("La búsqueda no recuperó evidencia suficiente.")
    citations = report.get("citations", [])
    if citations:
        table = document.add_table(rows=1, cols=4)
        table.style = "Light Shading Accent 1"
        for cell, label in zip(
            table.rows[0].cells, ("Documento", "Página", "Chunk", "Cita")
        ):
            cell.text = label
        for citation in citations:
            row = table.add_row().cells
            row[0].text = str(citation.get("doc_id", ""))
            row[1].text = str(citation.get("page_number", ""))
            row[2].text = str(citation.get("chunk_id", ""))
            row[3].text = str(citation.get("quote", citation.get("content", "")))[:1000]
    else:
        document.add_paragraph("No se recuperaron pasajes documentales.")
    if retrieval.get("retrieval_warning"):
        document.add_paragraph(str(retrieval["retrieval_warning"]))

    document.add_heading("Síntesis Gemini", level=1)
    assistant_response = report.get("assistant_response") or {}
    if assistant_response:
        document.add_paragraph(
            str(assistant_response.get("respuesta", ""))
        )
        for observation in assistant_response.get("observaciones", []):
            document.add_paragraph(
                f"{observation.get('tipo', 'observación')}: "
                f"{observation.get('texto', '')}",
                style="List Bullet",
            )
        for question in assistant_response.get("preguntas_aclaracion", []):
            document.add_paragraph(
                f"Pregunta pendiente: {question}",
                style="List Bullet",
            )
        document.add_paragraph(
            str(assistant_response.get("revision", "Pendiente de revisión humana."))
        )
    else:
        document.add_paragraph("No se generó síntesis Gemini.")

    document.add_heading("Revisión humana", level=1)
    decision = report.get("human_decision") or {}
    document.add_paragraph(
        f"Decisión: {decision.get('action', 'no registrada')}. "
        f"Nota: {decision.get('note') or 'sin nota'}"
    )
    document.add_heading("Incertidumbres y errores", level=1)
    for issue in [*report.get("uncertainties", []), *report.get("errors", [])]:
        document.add_paragraph(str(issue), style="List Bullet")
    if not report.get("uncertainties") and not report.get("errors"):
        document.add_paragraph("No se registraron incidencias.")

    document.add_heading("Mapa y límites de uso", level=1)
    map_image, map_note = _mapa_estatico(report)
    document.add_paragraph(map_note)
    if map_image:
        document.add_picture(BytesIO(map_image), width=Inches(6.5))
    document.add_paragraph(str(report.get("disclaimer", "")))

    document.add_heading("Herramientas ejecutadas", level=1)
    for call in report.get("tool_invocations", []):
        document.add_paragraph(
            f"{call.get('name')}: {call.get('status', 'sin estado')}",
            style="List Bullet",
        )

    output = BytesIO()
    document.save(output)
    return output.getvalue()
