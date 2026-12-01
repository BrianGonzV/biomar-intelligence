"""Crea metadatos candidatos desde un manifiesto Darwin Core sin aprobarlos."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[2]
MANIFEST = RAIZ / "data/raw/images/darwin_core_archive/manifest-darwin-core.csv"
IMAGENES = RAIZ / "data/raw/images"
CONFIG_CLASES = RAIZ / "configs/vision_clases.yaml"
METADATA = RAIZ / "data/raw/images/metadata.csv"
COLUMNAS = [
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
    "annotation_status",
    "quality_note",
]


def crear_metadata_candidata(
    manifest_path: Path = MANIFEST,
    output_path: Path = METADATA,
    image_root: Path = IMAGENES,
    class_config: Path = CONFIG_CLASES,
) -> dict:
    """Registra solo descargas existentes; derechos y anotaciones quedan pendientes."""
    catalogo = yaml.safe_load(class_config.read_text(encoding="utf-8"))
    etiquetas = {
        clase["nombre_cientifico"].strip().casefold(): clase["id"]
        for clase in catalogo["clases"]
        if clase.get("nombre_cientifico")
    }
    if output_path.exists():
        with output_path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            next(reader, None)
            if next(reader, None) is not None:
                raise ValueError("metadata.csv no está vacío; no se sobrescribió.")

    filas = []
    ids = set()
    omitidas = 0
    ausentes = []
    with manifest_path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row.get("status") != "downloaded":
                omitidas += 1
                continue
            especie = (row.get("requested_species") or "").strip().casefold()
            if especie not in etiquetas:
                raise ValueError(
                    f"Taxón sin clase explícita en {manifest_path}: "
                    f"{row.get('requested_species')!r}"
                )
            relative = Path("darwin_core_archive") / row["path"]
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError(f"Ruta de imagen no segura: {row['path']!r}")
            archivo = image_root / relative
            if not archivo.is_file():
                ausentes.append(relative.as_posix())
                continue
            file_path = relative.as_posix()
            image_id = file_path.replace("/", "__")
            if image_id in ids:
                raise ValueError(f"Ruta repetida en el manifiesto: {file_path}")
            ids.add(image_id)
            gbif_id = (row.get("gbif_id") or "").strip()
            if not gbif_id:
                raise ValueError(f"Falta gbif_id para {file_path}")
            source = (
                row.get("final_url", "").strip()
                or row.get("identifier", "").strip()
                or f"Darwin Core {row.get('source_archive', '')} record {gbif_id}"
            )
            filas.append(
                {
                    "image_id": image_id,
                    "file_path": file_path,
                    "species_label": etiquetas[especie],
                    "specimen_id": f"dwc-{gbif_id}",
                    "session_id": f"dwc-{gbif_id}",
                    "angle": "unknown",
                    "lighting": "unknown",
                    "source": source,
                    "license": row.get("license", "").strip() or "unknown",
                    "consent_status": "pending",
                    "capture_date": "",
                    "capture_date_source": "",
                    "image_quality": "pending",
                    "annotation_status": "pending",
                    "quality_note": (
                        "Etiqueta taxonómica preliminar del archivo y seleccion del "
                        "usuario; revision especializada, calidad, derechos, angulo, "
                        "iluminacion y fecha de captura pendientes. gbif_id es un "
                        "proxy de grupo, no confirma ejemplar o sesion."
                    ),
                }
            )

    if not filas:
        raise ValueError("El manifiesto no contiene imágenes descargadas.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNAS)
        writer.writeheader()
        writer.writerows(filas)
    return {
        "metadata_rows": len(filas),
        "omitted_non_downloaded_rows": omitidas,
        "missing_files_count": len(ausentes),
        "missing_files_examples": ausentes[:10],
        "labels": {
            label: sum(row["species_label"] == label for row in filas)
            for label in sorted({row["species_label"] for row in filas})
        },
        "authorized_for_modeling": 0,
        "output": str(output_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--output", type=Path, default=METADATA)
    parser.add_argument("--images", type=Path, default=IMAGENES)
    parser.add_argument("--classes", type=Path, default=CONFIG_CLASES)
    args = parser.parse_args()
    print(
        json.dumps(
            crear_metadata_candidata(
                args.manifest, args.output, args.images, args.classes
            ),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
