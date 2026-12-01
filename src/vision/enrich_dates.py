"""Completa fechas de observación desde registros públicos de GBIF."""

from __future__ import annotations

import argparse
import csv
import json
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

RAIZ = Path(__file__).resolve().parents[2]
METADATA = RAIZ / "data/raw/images/metadata.csv"
_GBIF_ID = re.compile(r"^dwc-(\d+)$")


def _obtener_fecha_evento(gbif_id: str) -> str | None:
    url = f"https://api.gbif.org/v1/occurrence/{gbif_id}"
    request = Request(url, headers={"User-Agent": "BioMar educational demo"})
    try:
        with urlopen(request, timeout=20) as response:
            record = json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            return None
        raise RuntimeError(f"GBIF respondió HTTP {exc.code} para {gbif_id}.") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"No se pudo consultar GBIF para {gbif_id}.") from exc

    raw_date = record.get("eventDate")
    if not raw_date:
        return None
    try:
        return date.fromisoformat(str(raw_date)[:10]).isoformat()
    except ValueError:
        return None


def enriquecer_fechas(
    metadata_path: Path = METADATA, *, max_workers: int = 4
) -> dict:
    if not 1 <= max_workers <= 8:
        raise ValueError("max_workers debe estar entre 1 y 8.")
    metadata_path = Path(metadata_path)
    with metadata_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or "capture_date" not in reader.fieldnames:
            raise ValueError("metadata.csv requiere la columna capture_date.")
        fieldnames = list(reader.fieldnames)
        if "capture_date_source" not in fieldnames:
            fieldnames.append("capture_date_source")
        if "quality_note" not in fieldnames:
            fieldnames.append("quality_note")
        rows = list(reader)

    ids_by_row = []
    ids_to_fetch = set()
    for row in rows:
        match = _GBIF_ID.fullmatch((row.get("specimen_id") or "").strip())
        gbif_id = match.group(1) if match else None
        ids_by_row.append(gbif_id)
        if gbif_id and not (row.get("capture_date") or "").strip():
            ids_to_fetch.add(gbif_id)

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        dates = dict(
            zip(
                sorted(ids_to_fetch),
                pool.map(_obtener_fecha_evento, sorted(ids_to_fetch)),
            )
        )

    updated = 0
    dated_ids = {key for key, value in dates.items() if value}
    for row, gbif_id in zip(rows, ids_by_row):
        if (
            gbif_id in dated_ids
            and not (row.get("capture_date") or "").strip()
        ):
            row["capture_date"] = dates[gbif_id]
            row["capture_date_source"] = (
                f"https://api.gbif.org/v1/occurrence/{gbif_id}#eventDate"
            )
            note = (row.get("quality_note") or "").strip()
            date_note = (
                "Fecha de observación de GBIF; no necesariamente coincide "
                "con la fecha exacta de la fotografía."
            )
            row["quality_note"] = f"{note} {date_note}".strip()
            updated += 1

    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=metadata_path.parent,
            delete=False,
            suffix=".tmp",
        ) as stream:
            temporary_path = Path(stream.name)
            writer = csv.DictWriter(stream, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        temporary_path.replace(metadata_path)
    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()

    return {
        "metadata_rows": len(rows),
        "rows_updated": updated,
        "unique_records_with_event_date": len(dated_ids),
        "unique_records_without_event_date": len(ids_to_fetch - dated_ids),
        "date_source": "GBIF occurrence.eventDate",
        "capture_date_is_exact_photo_timestamp": False,
        "output": str(metadata_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=METADATA)
    parser.add_argument("--max-workers", type=int, default=4)
    args = parser.parse_args()
    print(
        json.dumps(
            enriquecer_fechas(args.metadata, max_workers=args.max_workers),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
