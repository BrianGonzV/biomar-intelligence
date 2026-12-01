"""CLI para auditar el inventario y guardar reportes no destructivos."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

from src.vision.dataset import (
    auditar_dataset,
    candidatos_duplicados,
    cargar_metadata,
    crear_split_grupal,
)

RAIZ = Path(__file__).resolve().parents[2]
DIR_IMAGENES = RAIZ / "data/raw/images"
METADATA = DIR_IMAGENES / "metadata.csv"
SALIDA = RAIZ / "eval/vision"
PLANTILLA_METADATA = DIR_IMAGENES / "metadata_template.csv"
COLUMNAS_PLANTILLA = [
    "image_id",
    "file_path",
    "species_label",
    "specimen_id",
    "session_id",
    "angle",
    "lighting",
    "source",
    "license",
    "consent_status",
    "capture_date",
    "capture_date_source",
    "image_quality",
    "quality_note",
]
ESPECIES_POR_CARPETA = {
    "concha_de_abanico": "CONCHA_DE_ABANICO",
    "merluccius_gayi": "MERLUZA",
    "merluza": "MERLUZA",
    "pota": "POTA",
    "dosidicus_gigas": "POTA",
    "jurel": "JUREL",
    "trachurus_murphyi": "JUREL",
}


def crear_plantilla_metadata(
    dir_imagenes: Path = DIR_IMAGENES,
    salida: Path = PLANTILLA_METADATA,
) -> Path:
    """Escribe una plantilla sin afirmar autorización, ejemplar o sesión."""
    dir_imagenes, salida = Path(dir_imagenes), Path(salida)
    archivos = sorted(
        ruta
        for ruta in dir_imagenes.rglob("*")
        if ruta.is_file() and ruta.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}
    )
    salida.parent.mkdir(parents=True, exist_ok=True)
    with salida.open("w", newline="", encoding="utf-8-sig") as stream:
        escritor = csv.DictWriter(stream, fieldnames=COLUMNAS_PLANTILLA)
        escritor.writeheader()
        for ruta in archivos:
            relativa = ruta.relative_to(dir_imagenes).as_posix()
            image_id = hashlib.sha256(relativa.encode("utf-8")).hexdigest()[:16]
            etiqueta = ESPECIES_POR_CARPETA.get(
                ruta.parent.name.casefold(), "PENDIENTE_REVISION"
            )
            escritor.writerow(
                {
                    "image_id": image_id,
                    "file_path": relativa,
                    "species_label": etiqueta,
                    "specimen_id": f"PENDIENTE_{image_id}",
                    "session_id": f"PENDIENTE_{image_id}",
                    "angle": "unknown",
                    "lighting": "unknown",
                    "source": "pendiente_documentacion",
                    "license": "pending",
                    "consent_status": "pending",
                    "capture_date": "",
                    "capture_date_source": "",
                    "image_quality": "pending",
                    "quality_note": "Plantilla autogenerada; verificar y completar antes de entrenar.",
                }
            )
    return salida


def preparar(
    metadata_path: Path = METADATA,
    dir_imagenes: Path = DIR_IMAGENES,
    salida: Path = SALIDA,
) -> dict:
    metadata = cargar_metadata(metadata_path)
    auditoria = auditar_dataset(metadata, dir_imagenes)
    duplicados = candidatos_duplicados(auditoria)
    salida.mkdir(parents=True, exist_ok=True)
    auditoria.to_csv(salida / "auditoria_imagenes.csv", index=False)
    duplicados.to_csv(salida / "candidatos_duplicados.csv", index=False)
    conteo = {
        "metadata_rows": len(metadata),
        "files_valid": int(auditoria.valida.sum()) if len(auditoria) else 0,
        "authorized_for_modeling": int(auditoria.autorizada_para_modelado.sum())
        if len(auditoria)
        else 0,
        "exact_duplicates_excluded": int(metadata.duplicate_of.notna().sum())
        if len(metadata)
        else 0,
        "duplicate_pairs_for_review": len(duplicados),
        "dataset_status": "empty" if metadata.empty else "audited",
    }
    (salida / "resumen_dataset.json").write_text(
        json.dumps(conteo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    aptas = (
        metadata.loc[
            auditoria.autorizada_para_modelado.fillna(False).to_numpy()
            & auditoria.valida.fillna(False).to_numpy()
        ].copy()
        if len(metadata)
        else metadata
    )
    if not aptas.empty:
        try:
            split = crear_split_grupal(aptas, duplicate_pairs=duplicados)
            split.to_csv(RAIZ / "data/splits/vision_split.csv", index=False)
            conteo["split"] = split.split.value_counts().to_dict()
            (salida / "resumen_dataset.json").write_text(
                json.dumps(conteo, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        except ValueError as exc:
            conteo["split_blocked"] = str(exc)
            (salida / "resumen_dataset.json").write_text(
                json.dumps(conteo, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
    else:
        conteo["split_blocked"] = (
            "No hay imágenes autorizadas para modelado; completar anotación "
            "especializada y revisión de derechos."
        )
        (salida / "resumen_dataset.json").write_text(
            json.dumps(conteo, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return conteo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=METADATA)
    parser.add_argument("--imagenes", type=Path, default=DIR_IMAGENES)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    parser.add_argument(
        "--crear-plantilla",
        action="store_true",
        help="Genera una plantilla vacía de autorización y metadatos; no habilita entrenamiento.",
    )
    args = parser.parse_args()
    if args.crear_plantilla:
        ruta = crear_plantilla_metadata(args.imagenes)
        print(f"Plantilla creada en {ruta}. Complete y valide los campos pendientes.")
        return
    print(
        json.dumps(
            preparar(args.metadata, args.imagenes, args.salida),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
