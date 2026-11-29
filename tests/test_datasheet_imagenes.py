from pathlib import Path


def test_datasheet_declara_ausencia_de_dataset_y_rutas_de_control():
    ruta = Path(__file__).resolve().parents[1] / "docs" / "datasheet_imagenes.md"
    contenido = ruta.read_text(encoding="utf-8")

    assert "no describe un dataset entrenable todavía" in contenido
    assert "Imágenes incluidas | Ninguna" in contenido
    assert "Filas reales de metadatos | Ninguna" in contenido
    assert "No hay κ" in contenido
    for ruta_requerida in (
        "src/vision/metadatos.py",
        "src/vision/dedup.py",
        "src/vision/splits.py",
        "docs/inventario_imagenes.md",
        "configs/label_studio_vision.xml",
    ):
        assert ruta_requerida in contenido


def test_datasheet_no_convierte_ausencias_en_metricas():
    ruta = Path(__file__).resolve().parents[1] / "docs" / "datasheet_imagenes.md"
    contenido = ruta.read_text(encoding="utf-8")

    assert "no deben convertirse en cero, estimaciones" in contenido
    assert "No hay todavía conteos de exclusión" in contenido
    assert "No hay evidencia para declarar desempeño" in contenido
