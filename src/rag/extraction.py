"""Extracción fiel de texto página por página, con estado explícito para OCR."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import unicodedata
from collections import Counter
from pathlib import Path


def _normalizar(texto: str) -> str:
    texto = texto.replace("\u00ad", "")
    texto = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", texto)
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def _clave_linea(linea: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", linea).lower().split())


def extraer_pdf(
    pdf_path: Path,
    doc_id: str,
    document_title: str,
    output_jsonl: Path,
    *,
    activar_ocr: bool = False,
    idioma_ocr: str = "spa",
) -> dict:
    """Escribe una entrada JSONL por página sin completar texto ilegible."""
    try:
        import pymupdf as fitz
    except ImportError as exc:
        raise RuntimeError("Instala el extra `corpus`: uv sync --extra corpus") from exc
    pdf_path, output_jsonl = Path(pdf_path), Path(output_jsonl)
    if not pdf_path.is_file() or pdf_path.suffix.lower() != ".pdf":
        raise ValueError("La ruta debe referir a un PDF existente.")
    with pdf_path.open("rb") as stream:
        firma = stream.read(1024)
    if not firma.lstrip().startswith(b"%PDF-"):
        raise ValueError("El archivo no tiene firma PDF.")
    doc = fitz.open(pdf_path)
    paginas = []
    for numero, pagina in enumerate(doc, start=1):
        texto = _normalizar(pagina.get_text("text"))
        metodo, estado = "pymupdf", "ok"
        if not texto:
            if activar_ocr:
                try:
                    if not shutil.which("tesseract"):
                        raise RuntimeError("tesseract_no_instalado")
                    import pytesseract
                    from PIL import Image

                    pix = pagina.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                    imagen = Image.frombytes(
                        "RGB", [pix.width, pix.height], pix.samples
                    )
                    texto = _normalizar(
                        pytesseract.image_to_string(imagen, lang=idioma_ocr)
                    )
                    metodo, estado = (
                        "pymupdf+pytesseract",
                        "ocr_ok" if texto else "sin_texto",
                    )
                except (ImportError, RuntimeError, OSError) as exc:
                    estado = f"ocr_no_disponible:{type(exc).__name__}"
            else:
                estado = "requiere_ocr"
        paginas.append(
            {
                "doc_id": doc_id,
                "page_number": numero,
                "text": texto,
                "extraction_method": metodo,
                "extraction_status": estado,
                "document_title": document_title,
            }
        )
    doc.close()
    # Elimina solo encabezados/pies repetidos en zonas extremas y en >60% de páginas.
    ocurrencias = Counter()
    for item in paginas:
        lineas = item["text"].splitlines()
        for linea in (lineas[:2] + lineas[-2:]) if lineas else []:
            if len(linea.strip()) > 3:
                ocurrencias[_clave_linea(linea)] += 1
    repetidas = {
        linea
        for linea, cuenta in ocurrencias.items()
        if cuenta / max(len(paginas), 1) > 0.6
    }
    for item in paginas:
        lineas = item["text"].splitlines()
        item["text"] = "\n".join(
            linea for linea in lineas if _clave_linea(linea) not in repetidas
        ).strip()
    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with output_jsonl.open("w", encoding="utf-8", newline="\n") as archivo:
        for item in paginas:
            archivo.write(json.dumps(item, ensure_ascii=False) + "\n")
    return {
        "doc_id": doc_id,
        "pages": len(paginas),
        "pages_with_text": sum(bool(p["text"]) for p in paginas),
        "pages_needing_ocr": sum(
            p["extraction_status"] == "requiere_ocr" for p in paginas
        ),
        "output": str(output_jsonl),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest", type=Path, default=Path("data/corpus/manifest.csv")
    )
    parser.add_argument("--corpus", type=Path, default=Path("data/corpus"))
    parser.add_argument("--output", type=Path, default=Path("data/corpus_text"))
    parser.add_argument(
        "--ocr",
        action="store_true",
        help="Solicita OCR a Tesseract en páginas escaneadas.",
    )
    args = parser.parse_args()
    from src.rag.ingestion import cargar_manifest, documento_aprobado

    manifest = cargar_manifest(args.manifest)
    for columna in ("extraction_status", "extraction_path"):
        if columna not in manifest:
            manifest[columna] = ""
    for indice, fila in manifest.iterrows():
        if not documento_aprobado(fila):
            continue
        ruta_salida = args.output / f"{fila.doc_id}.jsonl"
        try:
            resultado = extraer_pdf(
                args.corpus / fila.filename,
                fila.doc_id,
                fila.title,
                ruta_salida,
                activar_ocr=args.ocr,
            )
            manifest.loc[indice, "page_count"] = str(resultado["pages"])
            manifest.loc[indice, "extraction_status"] = (
                "extraido_con_paginas_ocr_pendiente"
                if resultado["pages_needing_ocr"]
                else "extraido"
            )
            manifest.loc[indice, "extraction_path"] = str(ruta_salida.as_posix())
            print(json.dumps(resultado, ensure_ascii=False))
        except (RuntimeError, ValueError, OSError) as exc:
            manifest.loc[indice, "extraction_status"] = f"error:{type(exc).__name__}"
            print(
                json.dumps(
                    {"doc_id": fila.doc_id, "error": str(exc)}, ensure_ascii=False
                )
            )
    manifest.to_csv(args.manifest, index=False)


if __name__ == "__main__":
    main()
