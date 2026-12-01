"""CLI para auditar el inventario y guardar reportes no destructivos."""

from __future__ import annotations

import argparse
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
    args = parser.parse_args()
    print(
        json.dumps(
            preparar(args.metadata, args.imagenes, args.salida),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
