"""Fragmentación con límite por página, tamaños versionados y tokens cl100k_base."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

from src.rag.ingestion import documento_aprobado


@lru_cache(maxsize=1)
def _encoding():
    try:
        import tiktoken
    except ImportError as exc:
        raise RuntimeError("Instala la dependencia `tiktoken` del proyecto.") from exc
    return tiktoken.get_encoding("cl100k_base")


def _seccion(texto: str) -> str:
    for linea in texto.splitlines():
        linea = linea.strip()
        if 3 <= len(linea) <= 140 and (
            linea.isupper()
            or re.match(
                r"^(\d+(\.\d+)*\s+|cap[ií]tulo\s+|[A-ZÁÉÍÓÚÑ][^.!?]{2,80}$)", linea
            )
        ):
            return re.sub(r"\s+", " ", linea)
    return "sin_seccion_detectada"


def fragmentar_paginas(
    paginas_jsonl: Path,
    metadata: dict,
    *,
    max_tokens: int,
    overlap_tokens: int = 40,
) -> list[dict]:
    """Divide cada página independientemente para mantener locatable la cita."""
    if max_tokens < 32 or overlap_tokens < 0 or overlap_tokens >= max_tokens:
        raise ValueError("Se requiere max_tokens >=32 y 0<=overlap<max_tokens.")
    encoding = _encoding()
    chunks = []
    for linea in Path(paginas_jsonl).read_text(encoding="utf-8").splitlines():
        if not linea.strip():
            continue
        pagina = json.loads(linea)
        contenido = pagina.get("text", "").strip()
        if not contenido:
            continue
        tokens = encoding.encode(contenido)
        step = max_tokens - overlap_tokens
        seccion = _seccion(contenido)
        for inicio in range(0, len(tokens), step):
            segmento = encoding.decode(tokens[inicio : inicio + max_tokens]).strip()
            if not segmento:
                continue
            numero = int(pagina["page_number"])
            chunk_id = hashlib.sha256(
                f"{pagina['doc_id']}|{numero}|{inicio}|{segmento}".encode()
            ).hexdigest()[:24]
            chunks.append(
                {
                    "chunk_id": chunk_id,
                    "doc_id": pagina["doc_id"],
                    "page_number": numero,
                    "section": seccion,
                    "species": metadata.get("species", ""),
                    "document_type": metadata.get("document_type", ""),
                    "validity": metadata.get(
                        "validity", "no_aplica_documento_cientifico"
                    ),
                    "validity_start": metadata.get("validity_start", ""),
                    "validity_end": metadata.get("validity_end", ""),
                    "source": metadata.get("source_url", ""),
                    "document_title": pagina.get(
                        "document_title", metadata.get("title", "")
                    ),
                    "content": segmento,
                    "token_count": len(tokens[inicio : inicio + max_tokens]),
                    "tokenizer": "cl100k_base",
                    "chunk_size": max_tokens,
                }
            )
            if inicio + max_tokens >= len(tokens):
                break
    return chunks


def generar_configuraciones(
    pages_dir: Path,
    manifest_path: Path,
    output_dir: Path,
    *,
    sizes: tuple[int, ...] = (300, 500, 800),
    overlap_tokens: int = 40,
) -> dict:
    manifest = pd.read_csv(manifest_path, dtype=str, keep_default_na=False)
    salida = Path(output_dir)
    salida.mkdir(parents=True, exist_ok=True)
    resumen = {}
    for tamano in sizes:
        archivo_salida = salida / f"chunks_{tamano}.jsonl"
        cantidad = 0
        with archivo_salida.open("w", encoding="utf-8", newline="\n") as writer:
            for fila in manifest.to_dict("records"):
                if not documento_aprobado(fila):
                    continue
                ruta = Path(pages_dir) / f"{fila['doc_id']}.jsonl"
                if not ruta.is_file():
                    continue
                vigencia = (
                    (
                        f"{fila.get('validity_start', '') or 'desconocida'}"
                        f"/{fila.get('validity_end', '') or 'abierta'}"
                    )
                    if fila.get("document_type", "").startswith("norma")
                    else "no_aplica_documento_cientifico"
                )
                metadata = {
                    **fila,
                    "validity": vigencia,
                }
                for chunk in fragmentar_paginas(
                    ruta, metadata, max_tokens=tamano, overlap_tokens=overlap_tokens
                ):
                    writer.write(json.dumps(chunk, ensure_ascii=False) + "\n")
                    cantidad += 1
        resumen[str(tamano)] = {"chunks": cantidad, "file": str(archivo_salida)}
    return {
        "tokenizer": "cl100k_base",
        "overlap_tokens": overlap_tokens,
        "configs": resumen,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=Path, default=Path("data/corpus_text"))
    parser.add_argument(
        "--manifest", type=Path, default=Path("data/corpus/manifest.csv")
    )
    parser.add_argument("--output", type=Path, default=Path("data/corpus_chunks"))
    args = parser.parse_args()
    print(
        json.dumps(
            generar_configuraciones(args.pages, args.manifest, args.output),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
