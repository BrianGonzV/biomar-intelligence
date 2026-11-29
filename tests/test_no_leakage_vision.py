import pytest

from src.vision.splits import asignar_splits_agrupados, validar_sin_fuga


@pytest.fixture
def registros():
    return [
        {"imagen_id": "img-001", "ejemplar_id": "ejemplar-01", "sesion_id": "sesion-01", "especie_propuesta": "pota"},
        {"imagen_id": "img-002", "ejemplar_id": "ejemplar-01", "sesion_id": "sesion-02", "especie_propuesta": "pota"},
        {"imagen_id": "img-003", "ejemplar_id": "ejemplar-02", "sesion_id": "sesion-02", "especie_propuesta": "pota"},
        {"imagen_id": "img-004", "ejemplar_id": "ejemplar-03", "sesion_id": "sesion-03", "especie_propuesta": "concha_de_abanico"},
        {"imagen_id": "img-005", "ejemplar_id": "ejemplar-04", "sesion_id": "sesion-04", "especie_propuesta": "concha_de_abanico"},
        {"imagen_id": "img-006", "ejemplar_id": "ejemplar-05", "sesion_id": "sesion-05", "especie_propuesta": "merluza"},
        {"imagen_id": "img-007", "ejemplar_id": "ejemplar-06", "sesion_id": "sesion-06", "especie_propuesta": "merluza"},
    ]


def test_asigna_splits_reproducibles_y_respeta_conexiones_transitivas(registros):
    primero = asignar_splits_agrupados(registros, semilla=19)
    segundo = asignar_splits_agrupados(registros, semilla=19)
    por_imagen = {registro["imagen_id"]: registro["split"] for registro in primero}

    assert primero == segundo
    assert {por_imagen[f"img-00{numero}"] for numero in range(1, 4)} == {
        por_imagen["img-001"]
    }
    assert set(por_imagen.values()) == {"entrenamiento", "validacion", "prueba"}
    assert validar_sin_fuga(primero)["componentes"] == 5


def test_validador_rechaza_fuga_dentro_de_componente(registros):
    particion = asignar_splits_agrupados(registros, semilla=19)
    particion[2]["split"] = (
        "prueba" if particion[2]["split"] != "prueba" else "validacion"
    )

    with pytest.raises(ValueError, match="cruza más de un split"):
        validar_sin_fuga(particion)


def test_rechaza_pocos_componentes_y_taxon_fuera_del_catalogo(registros):
    with pytest.raises(ValueError, match="al menos tres componentes"):
        asignar_splits_agrupados(registros[:3])

    registros[-1]["especie_propuesta"] = "taxon_invalido"
    with pytest.raises(ValueError, match="fuera del catálogo"):
        asignar_splits_agrupados(registros)


def test_rechaza_particion_sin_los_tres_splits(registros):
    particion = [registro | {"split": "entrenamiento"} for registro in registros]

    with pytest.raises(ValueError, match="Cada split"):
        validar_sin_fuga(particion)
