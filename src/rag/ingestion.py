"""Descarga controlada de PDFs con lista permitida, hash y no sobrescritura."""

from __future__ import annotations

import argparse
import csv
import hashlib
import tempfile
from datetime import date
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import pandas as pd

COLUMNAS = [
    "doc_id",
    "filename",
    "document_type",
    "institution",
    "title",
    "publication_date",
    "validity_start",
    "validity_end",
    "species",
    "source_url",
    "download_url",
    "license",
    "page_count",
    "download_date",
    "checksum",
    "verification_status",
    "download_approved",
    "download_status",
]
DOMINIOS_PERMITIDOS = {"repositorio.imarpe.gob.pe"}
MAX_BYTES = 100 * 1024 * 1024


def cargar_manifest(ruta: Path) -> pd.DataFrame:
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    faltantes = set(COLUMNAS) - set(tabla.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas del manifest: {sorted(faltantes)}")
    if tabla.doc_id.duplicated().any():
        raise ValueError("doc_id debe ser único.")
    for fila in tabla.to_dict("records"):
        if (
            not fila["doc_id"].strip()
            or Path(fila["filename"]).name != fila["filename"]
        ):
            raise ValueError("doc_id y filename deben ser seguros y no vacíos.")
        if fila["verification_status"] not in {"verificado", "pendiente", "rechazado"}:
            raise ValueError(f"verification_status no reconocido: {fila['doc_id']}")
    return tabla


def _url_aprobada(url: str, dominios: set[str]) -> bool:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and any(
        host == domain or host.endswith("." + domain) for domain in dominios
    )


def documento_aprobado(fila) -> bool:
    """Un documento solo entra al corpus tras validar derechos y descarga."""
    return (
        fila["verification_status"] == "verificado"
        and fila["download_approved"].strip().lower() == "true"
        and fila["download_status"] in {"descargado", "existente_no_sobrescrito"}
    )


def descargar_documentos(
    manifest_path: Path,
    directorio: Path,
    *,
    dominios_permitidos: set[str] | None = None,
    max_bytes: int = MAX_BYTES,
    timeout: float = 20,
) -> dict:
    """Descarga solo filas verificadas/aprobadas. Archivos existentes no cambian."""
    dominios = dominios_permitidos or DOMINIOS_PERMITIDOS
    tabla = cargar_manifest(manifest_path)
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    hash_existente = {}
    for ruta in directorio.glob("*.pdf"):
        digest = hashlib.sha256(ruta.read_bytes()).hexdigest()
        hash_existente[digest] = ruta.name
    errores = []
    descargados = duplicados = omitidos = 0
    for indice, fila in tabla.iterrows():
        destino = directorio / fila.filename
        if (
            fila.verification_status != "verificado"
            or fila.download_approved.lower() != "true"
        ):
            tabla.loc[indice, "download_status"] = "omitido_no_aprobado"
            omitidos += 1
            continue
        if not _url_aprobada(fila.download_url, dominios):
            tabla.loc[indice, "download_status"] = "rechazado_dominio"
            errores.append(
                {"doc_id": fila.doc_id, "error": "dominio_o_esquema_no_permitido"}
            )
            continue
        if destino.exists():
            tabla.loc[indice, "download_status"] = "existente_no_sobrescrito"
            tabla.loc[indice, "checksum"] = hashlib.sha256(
                destino.read_bytes()
            ).hexdigest()
            continue
        temporal = None
        try:
            request = Request(
                fila.download_url, headers={"User-Agent": "BioMarIntelligence/1.0"}
            )
            with urlopen(request, timeout=timeout) as response:
                if not _url_aprobada(response.geturl(), dominios):
                    raise ValueError("redirect_dominio_no_permitido")
                contenido = response.read(max_bytes + 1)
            if len(contenido) > max_bytes:
                raise ValueError("archivo_supera_limite")
            if not contenido.startswith(b"%PDF-"):
                raise ValueError("respuesta_no_es_pdf")
            digest = hashlib.sha256(contenido).hexdigest()
            if digest in hash_existente:
                tabla.loc[indice, "download_status"] = (
                    f"duplicado_de:{hash_existente[digest]}"
                )
                tabla.loc[indice, "checksum"] = digest
                duplicados += 1
                continue
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=directorio,
                prefix=".ingesta-",
                suffix=".tmp",
                delete=False,
            ) as archivo:
                temporal = Path(archivo.name)
                archivo.write(contenido)
            # Exclusivo: evita sobreescribir un archivo creado concurrentemente.
            with temporal.open("rb") as origen, destino.open("xb") as salida:
                salida.write(origen.read())
            temporal.unlink(missing_ok=True)
            temporal = None
            hash_existente[digest] = destino.name
            tabla.loc[indice, "checksum"] = digest
            tabla.loc[indice, "download_date"] = date.today().isoformat()
            tabla.loc[indice, "download_status"] = "descargado"
            descargados += 1
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
            tabla.loc[indice, "download_status"] = "error"
            errores.append(
                {"doc_id": fila.doc_id, "error": f"{type(exc).__name__}:{exc}"}
            )
        finally:
            if temporal:
                temporal.unlink(missing_ok=True)
    tabla.to_csv(manifest_path, index=False, quoting=csv.QUOTE_MINIMAL)
    error_path = directorio / "errores_descarga.csv"
    pd.DataFrame(errores, columns=["doc_id", "error"]).to_csv(error_path, index=False)
    return {
        "descargados": descargados,
        "duplicados": duplicados,
        "omitidos": omitidos,
        "errores": len(errores),
        "manifest": str(manifest_path),
        "errores_path": str(error_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest", type=Path, default=Path("data/corpus/manifest.csv")
    )
    parser.add_argument("--output", type=Path, default=Path("data/corpus"))
    args = parser.parse_args()
    import json

    print(
        json.dumps(
            descargar_documentos(args.manifest, args.output),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
