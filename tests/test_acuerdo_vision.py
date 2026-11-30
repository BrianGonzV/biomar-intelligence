import csv

import pytest

from src.vision.acuerdo import calcular_acuerdo_taxonomico, cargar_anotaciones_csv


@pytest.fixture
def rondas():
    a = [
        {"imagen_id": "img-001", "anotador_id_pseudonimo": "anotador-a", "ronda": "r1", "taxon": "pota"},
        {"imagen_id": "img-002", "anotador_id_pseudonimo": "anotador-a", "ronda": "r1", "taxon": "pota"},
        {"imagen_id": "img-003", "anotador_id_pseudonimo": "anotador-a", "ronda": "r1", "taxon": "concha_de_abanico"},
        {"imagen_id": "img-004", "anotador_id_pseudonimo": "anotador-a", "ronda": "r1", "taxon": "no_identificable"},
    ]
    b = [
        {"imagen_id": "img-001", "anotador_id_pseudonimo": "anotador-b", "ronda": "r1", "taxon": "pota"},
        {"imagen_id": "img-002", "anotador_id_pseudonimo": "anotador-b", "ronda": "r1", "taxon": "concha_de_abanico"},
        {"imagen_id": "img-003", "anotador_id_pseudonimo": "anotador-b", "ronda": "r1", "taxon": "concha_de_abanico"},
        {"imagen_id": "img-004", "anotador_id_pseudonimo": "anotador-b", "ronda": "r1", "taxon": "no_identificable"},
    ]
    return a, b


def test_calcula_kappa_y_conserva_discrepancias(rondas):
    resultado = calcular_acuerdo_taxonomico(*rondas)

    assert resultado["n_imagenes"] == 4
    assert resultado["acuerdo_observado"] == pytest.approx(0.75)
    assert resultado["kappa_cohen"] == pytest.approx(7 / 11)
    assert resultado["discrepancias"] == [
        {
            "imagen_id": "img-002",
            "taxon_anotador_a": "pota",
            "taxon_anotador_b": "concha_de_abanico",
        }
    ]


def test_rechaza_rondas_no_independientes_o_con_universo_distinto(rondas):
    a, b = rondas
    for fila in b:
        fila["anotador_id_pseudonimo"] = "anotador-a"
    with pytest.raises(ValueError, match="anotadores distintos"):
        calcular_acuerdo_taxonomico(a, b)

    for fila in b:
        fila["anotador_id_pseudonimo"] = "anotador-b"
    b.pop()
    with pytest.raises(ValueError, match="mismo conjunto"):
        calcular_acuerdo_taxonomico(a, b)


def test_rechaza_taxon_ajeno_y_muestra_sin_variacion(rondas):
    a, b = rondas
    b[0]["taxon"] = "taxon_inventado"
    with pytest.raises(ValueError, match="fuera del catálogo"):
        calcular_acuerdo_taxonomico(a, b)

    for fila in a + b:
        fila["taxon"] = "pota"
    with pytest.raises(ValueError, match="menos de dos clases"):
        calcular_acuerdo_taxonomico(a, b)


def test_lee_csv_canonico_y_rechaza_columnas_faltantes(tmp_path, rondas):
    ruta = tmp_path / "ronda.csv"
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=rondas[0][0].keys())
        escritor.writeheader()
        escritor.writerows(rondas[0])
    assert cargar_anotaciones_csv(ruta) == rondas[0]

    invalido = tmp_path / "invalido.csv"
    invalido.write_text("imagen_id,taxon\\nimg-001,pota\\n", encoding="utf-8")
    with pytest.raises(ValueError, match="anotador_id_pseudonimo"):
        cargar_anotaciones_csv(invalido)
