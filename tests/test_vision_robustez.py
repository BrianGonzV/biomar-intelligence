import io
from pathlib import Path

import pytest
from PIL import Image

from src.vision.identificar import identificar_especie
from src.vision.inference import identificar_especie as identificar_especie_legacy


def _imagen_valida(ruta: Path) -> None:
    Image.new("RGB", (12, 8), color=(10, 20, 30)).save(ruta)


def test_extension_incorrecta_devuelve_noevaluable(tmp_path):
    ruta = tmp_path / "image.txt"
    ruta.write_bytes(_png())
    assert identificar_especie_legacy(ruta).estado == "noevaluable"

    resultado = identificar_especie(ruta)

def test_imagen_corrupta_en_ruta_devuelve_noevaluable(tmp_path):
    ruta = tmp_path / "image.jpg"
    ruta.write_bytes(b"bad data")
    assert identificar_especie_legacy(ruta).estado == "noevaluable"


def test_mime_declarado_incorrecto_devuelve_noevaluable():
    resultado = identificar_especie_legacy(_png(), mime_type="image/webp")
    assert resultado.estado == "noevaluable"


def test_archivo_valido_sin_checkpoint_no_falla():
    resultado = identificar_especie_legacy(
        _png(), model_path="eval/vision/no-model.pt"
    )
    assert resultado.estado == "modelo_no_cargado"


def _imagen_valida(ruta: Path) -> None:
    Image.new("RGB", (12, 8), color=(10, 20, 30)).save(ruta)


def test_imagen_valida_sin_modelo_expone_estado_seguro(tmp_path):
    ruta = tmp_path / "ejemplo.png"
    _imagen_valida(ruta)

    resultado = identificar_especie(ruta)

    assert resultado.estado == "modelo_no_cargado"
    assert resultado.especie is None
    assert resultado.mime == "image/png"
    assert (resultado.ancho, resultado.alto) == (12, 8)
    assert resultado.requiere_revision is True


def test_rechaza_extension_mime_tamano_y_archivo_corrupto(tmp_path):
    texto = tmp_path / "archivo.txt"
    texto.write_text("no es una imagen", encoding="utf-8")
    assert identificar_especie(texto).estado == "entrada_invalida"

    png = tmp_path / "original.png"
    _imagen_valida(png)
    renombrada = tmp_path / "renombrada.jpg"
    png.rename(renombrada)
    assert identificar_especie(renombrada).estado == "entrada_invalida"

    corrupta = tmp_path / "corrupta.jpg"
    corrupta.write_bytes(b"no es una imagen")
    assert identificar_especie(corrupta).estado == "imagen_corrupta"

    grande = tmp_path / "grande.png"
    grande.write_bytes(b"x" * 11)
    assert identificar_especie(grande, max_bytes=10).estado == "entrada_invalida"


def test_propuesta_rechazo_y_respuesta_invalida_del_predictor(tmp_path):
    ruta = tmp_path / "ejemplo.png"
    _imagen_valida(ruta)

    identificada = identificar_especie(
        ruta,
        predictor=lambda imagen: {"especie": "pota", "confianza": 0.9},
        version_modelo="prueba-1",
    )
    assert identificada.estado == "identificada"
    assert identificada.especie == "pota"
    assert identificada.version_modelo == "prueba-1"

    rechazada = identificar_especie(
        ruta,
        predictor=lambda imagen: {"especie": "pota", "confianza": 0.2},
        umbral_rechazo=0.5,
    )
    assert rechazada.estado == "rechazada"
    assert rechazada.especie is None

    invalida = identificar_especie(
        ruta,
        predictor=lambda imagen: {"especie": "fuera_catalogo", "confianza": 0.9},
    )
    assert invalida.estado == "modelo_invalido"


def test_rechaza_limites_no_validos():
    with pytest.raises(ValueError, match="positivos"):
        identificar_especie("no-importa.png", max_bytes=0)
    with pytest.raises(ValueError, match="entre 0 y 1"):
        identificar_especie("no-importa.png", umbral_rechazo=1.1)
