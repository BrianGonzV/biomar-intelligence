import pandas as pd
import pytest

from src.vision.dataset import crear_split_grupal, validar_no_fuga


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
