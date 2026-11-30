from pathlib import Path
from shutil import copyfile

import pytest
from PIL import Image, ImageDraw

from src.vision.dedup import (
    analizar_imagenes,
    candidatos_por_embedding,
    distancia_phash,
    phash_imagen,
)


def _crear_patron(ruta: Path, desplazamiento: int = 0) -> None:
    imagen = Image.new("L", (64, 64), color=255)
    dibujo = ImageDraw.Draw(imagen)
    dibujo.rectangle(
        (8 + desplazamiento, 12, 36 + desplazamiento, 48), fill=0
    )
    dibujo.ellipse((42, 8, 56, 22), fill=96)
    imagen.save(ruta)


def test_identifica_corrupcion_duplicado_exacto_y_candidato_perceptual(tmp_path):
    original = tmp_path / "original.png"
    exacta = tmp_path / "exacta.png"
    similar = tmp_path / "similar.png"
    corrupta = tmp_path / "corrupta.jpg"
    _crear_patron(original)
    copyfile(original, exacta)
    _crear_patron(similar, desplazamiento=2)
    corrupta.write_bytes(b"no es una imagen")

    distancia = distancia_phash(phash_imagen(original), phash_imagen(similar))
    reporte = analizar_imagenes(
        [original, exacta, similar, corrupta], umbral_hamming=distancia
    )

    assert len(reporte["validas"]) == 3
    assert reporte["corruptas"] == [
        {"archivo": str(corrupta), "error": "UnidentifiedImageError"}
    ]
    assert reporte["duplicados_exactos"] == [
        {
            "sha256": reporte["validas"][0]["sha256"],
            "archivos": sorted([str(original), str(exacta)]),
        }
    ]
    assert len(reporte["candidatos_perceptuales"]) == 1
    candidato = reporte["candidatos_perceptuales"][0]
    assert {candidato["archivo_a"], candidato["archivo_b"]} in (
        {str(original), str(similar)},
        {str(exacta), str(similar)},
    )
    assert candidato["distancia_hamming"] == distancia


def test_phash_exige_formato_valido():
    with pytest.raises(ValueError, match="16 caracteres"):
        distancia_phash("123", "0" * 16)
    with pytest.raises(ValueError, match="hexadecimal"):
        distancia_phash("z" * 16, "0" * 16)
    with pytest.raises(ValueError, match="entre 0 y 64"):
        analizar_imagenes([], umbral_hamming=65)


def test_compara_embeddings_sin_cargar_modelo():
    candidatos = candidatos_por_embedding(
        {
            "img-001": [1.0, 0.0],
            "img-002": [0.99, 0.01],
            "img-003": [0.0, 1.0],
        },
        umbral_similitud=0.98,
    )

    assert len(candidatos) == 1
    assert candidatos[0]["imagen_a"] == "img-001"
    assert candidatos[0]["imagen_b"] == "img-002"
    assert candidatos[0]["similitud_coseno"] > 0.98


def test_rechaza_embeddings_incompatibles_o_invalidos():
    with pytest.raises(ValueError, match="misma dimensión"):
        candidatos_por_embedding(
            {"img-001": [1.0], "img-002": [1.0, 0.0]}, umbral_similitud=0.9
        )
    with pytest.raises(ValueError, match="norma cero"):
        candidatos_por_embedding({"img-001": [0.0]}, umbral_similitud=0.9)
    with pytest.raises(ValueError, match="entre 0 y 1"):
        candidatos_por_embedding({}, umbral_similitud=1.1)
