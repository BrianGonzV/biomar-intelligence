"""Intercambio de tareas y resultados con Label Studio sin subir imágenes."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote

import pandas as pd


def exportar_tareas(metadata: pd.DataFrame, raiz: Path, salida: Path) -> Path:
    """Crea tareas Label Studio para archivos verificados, respetando rutas locales."""
    tareas = []
    for row in metadata.to_dict("records"):
        ruta = (Path(raiz) / row["file_path"]).resolve()
        if not ruta.is_file():
            continue
        relativa = ruta.relative_to(Path(raiz).resolve()).as_posix()
        tareas.append(
            {
                "data": {
                    "image": f"/data/local-files/?d={quote(relativa, safe='/')}",
                    "image_id": row["image_id"],
                    "specimen_id": row["specimen_id"],
                    "session_id": row["session_id"],
                }
            }
        )
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(
        json.dumps(tareas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return salida


def leer_exportacion_label_studio(ruta: Path) -> pd.DataFrame:
    """Extrae anotaciones de export JSON, conserva una fila por anotador/imagen."""
    contenido = json.loads(Path(ruta).read_text(encoding="utf-8"))
    filas = []
    for tarea in contenido:
        image_id = tarea.get("data", {}).get("image_id")
        for anotacion in tarea.get("annotations", []):
            resultados = anotacion.get("result", [])
            por_tipo = {}
            for item in resultados:
                nombre = item.get("from_name")
                valor = item.get("value", {})
                if nombre == "species":
                    por_tipo["species_label"] = (valor.get("choices") or [None])[0]
                elif nombre in {"angle", "lighting", "quality"}:
                    por_tipo[nombre] = (valor.get("choices") or [None])[0]
            filas.append(
                {
                    "image_id": image_id,
                    "annotator_id": str(anotacion.get("completed_by", "unknown")),
                    **por_tipo,
                }
            )
    return pd.DataFrame(filas)
