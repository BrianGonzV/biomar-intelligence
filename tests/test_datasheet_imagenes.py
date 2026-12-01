from pathlib import Path


def test_datasheet_refleja_dataset_local_y_bloqueos_de_autorizacion():
    ruta = Path(__file__).resolve().parents[1] / "docs" / "datasheet_imagenes.md"
    contenido = " ".join(ruta.read_text(encoding="utf-8").split())

    assert "El inventario local contiene 376 fotografías legibles" in contenido
    assert "192 concha de abanico" in contenido
    assert "Para el experimento se admitieron 358 fotografías" in contenido
    assert "`NO_IDENTIFICABLE` es una salida de abstención" in contenido
    assert "No es autorización para uso operativo" in contenido
    for ruta_requerida in (
        "data/raw/images/metadata.csv",
        "src/vision/prepare.py",
        "docs/inventario_imagenes.md",
        "eval/vision/resumen_dataset.json",
    ):
        assert ruta_requerida in contenido


def test_datasheet_registra_licencias_duplicados_y_limites_reales():
    ruta = Path(__file__).resolve().parents[1] / "docs" / "datasheet_imagenes.md"
    contenido = " ".join(ruta.read_text(encoding="utf-8").split())

    assert "CC BY-NC 4.0 | 333" in contenido
    assert "“Usage Conditions Apply” | 2" in contenido
    assert "siete pares visuales candidatos" in contenido
    assert "La evaluación futura" not in contenido
    assert "ECE 0,080" in contenido
