import pytest

<<<<<<< HEAD
from src.vision.splits import asignar_splits_agrupados, validar_sin_fuga
=======
from src.vision.dataset import (
    crear_split_grupal,
    validar_no_fuga,
)
from src.vision.splits import (
    asignar_splits_agrupados,
    validar_sin_fuga,
)


def _metadata():
    filas = []
    for clase in ("POTA", "MERLUZA", "CONCHA_DE_ABANICO"):
        for i in range(6):
            filas.append(
                {
                    "image_id": f"{clase}-{i}",
                    "species_label": clase,
                    "specimen_id": f"SP-{clase}-{i}",
                    "session_id": f"SES-{clase}-{i}",
                }
            )
    return pd.DataFrame(filas)


def test_split_estratificado_aisla_ejemplar_y_sesion():
    split = crear_split_grupal(_metadata(), semilla=7)
    assert set(split.split) == {"train", "validation", "test"}
    validar_no_fuga(split)
    for _, grupo in split.groupby("split"):
        assert set(grupo.species_label) == {"POTA", "MERLUZA", "CONCHA_DE_ABANICO"}


def test_split_une_componentes_que_comparten_sesion():
    metadata = _metadata()
    metadata.loc[metadata.image_id.eq("POTA-0"), "session_id"] = "SES-SHARED"
    metadata.loc[metadata.image_id.eq("MERLUZA-0"), "session_id"] = "SES-SHARED"
    split = crear_split_grupal(metadata, semilla=10)
    compartidas = split[split.session_id.eq("SES-SHARED")]
    assert compartidas.split.nunique() == 1
    assert compartidas.group_id.nunique() == 1


def test_split_agrupa_candidatos_duplicados_de_distintas_sesiones():
    metadata = _metadata()
    pares = pd.DataFrame(
        [{"image_id_a": "POTA-0", "image_id_b": "POTA-1"}]
    )

    split = crear_split_grupal(metadata, duplicate_pairs=pares)

    duplicadas = split[split.image_id.isin(["POTA-0", "POTA-1"])]
    assert duplicadas.split.nunique() == 1
    assert duplicadas.group_id.nunique() == 1


def test_split_bloquea_candidatos_duplicados_con_especies_en_conflicto():
    metadata = _metadata()
    pares = pd.DataFrame(
        [{"image_id_a": "POTA-0", "image_id_b": "MERLUZA-0"}]
    )

    with pytest.raises(ValueError, match="etiquetas de especie en conflicto"):
        crear_split_grupal(metadata, duplicate_pairs=pares)


def test_validador_detecta_fuga_de_ejemplar():
    split = pd.DataFrame(
        {
            "image_id": ["a", "b"],
            "split": ["train", "test"],
            "specimen_id": ["SP-1", "SP-1"],
            "session_id": ["S1", "S2"],
        }
    )
    with pytest.raises(ValueError, match="specimen_id"):
        validar_no_fuga(split)


def test_split_insuficiente_no_inventa_particiones():
    datos = _metadata().groupby("species_label", group_keys=False).head(2)
    with pytest.raises(ValueError, match="grupos independientes"):
        crear_split_grupal(datos)
>>>>>>> c0ace0b (etapa 4)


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
