import io

from PIL import Image

from src.vision.inference import identificar_especie


def _png():
    stream = io.BytesIO()
    Image.new("RGB", (16, 16), "blue").save(stream, format="PNG")
    return stream.getvalue()


def test_extension_incorrecta_devuelve_noevaluable(tmp_path):
    ruta = tmp_path / "image.txt"
    ruta.write_bytes(_png())
    assert identificar_especie(ruta).estado == "noevaluable"


def test_imagen_corrupta_en_ruta_devuelve_noevaluable(tmp_path):
    ruta = tmp_path / "image.jpg"
    ruta.write_bytes(b"bad data")
    assert identificar_especie(ruta).estado == "noevaluable"


def test_mime_declarado_incorrecto_devuelve_noevaluable():
    resultado = identificar_especie(_png(), mime_type="image/webp")
    assert resultado.estado == "noevaluable"


def test_archivo_valido_sin_checkpoint_no_falla():
    resultado = identificar_especie(_png(), model_path="eval/vision/no-model.pt")
    assert resultado.estado == "modelo_no_cargado"
