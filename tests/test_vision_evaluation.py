import pandas as pd
import pytest
from PIL import Image

from src.vision.evaluation import (
    evaluar_abstencion_ood,
    evaluar_checkpoint,
    evaluar_predicciones,
)


def test_evaluar_abstencion_mide_rechazo_de_ood_y_cobertura_conocida():
    tabla = pd.DataFrame(
        {
            "species_label": ["POTA", "MERLUZA", "NO_IDENTIFICABLE", "NO_IDENTIFICABLE"],
            "prob__POTA": [0.9, 0.6, 0.95, 0.4],
            "prob__MERLUZA": [0.1, 0.4, 0.05, 0.6],
        }
    )

    resultado = evaluar_abstencion_ood(
        tabla,
        prob_cols=["prob__POTA", "prob__MERLUZA"],
        umbral_rechazo=0.7,
    )

    assert resultado["n_ood"] == 2
    assert resultado["n_conocidas"] == 2
    assert resultado["ood_rechazadas"] == 1
    assert resultado["ood_aceptadas_indebidamente"] == 1
    assert resultado["sensibilidad_ood"] == 0.5
    assert resultado["tasa_aceptacion_indebida_ood"] == 0.5
    assert resultado["cobertura_conocidas"] == 0.5


def test_evaluar_abstencion_exige_conocidos_y_ejemplos_ood():
    tabla = pd.DataFrame(
        {
            "species_label": ["POTA"],
            "prob__POTA": [0.9],
            "prob__MERLUZA": [0.1],
        }
    )

    with pytest.raises(ValueError, match="NO_IDENTIFICABLE"):
        evaluar_abstencion_ood(
            tabla,
            prob_cols=["prob__POTA", "prob__MERLUZA"],
            umbral_rechazo=0.7,
        )


def test_metricas_de_umbral_reportan_cobertura_y_riesgo_selectivo():
    tabla = pd.DataFrame(
        {
            "species_label": ["POTA", "MERLUZA"],
            "prediction": ["POTA", "POTA"],
            "prob__POTA": [0.9, 0.6],
            "prob__MERLUZA": [0.1, 0.4],
        }
    )

    resultado = evaluar_predicciones(
        tabla,
        prob_cols=["prob__POTA", "prob__MERLUZA"],
        umbral_rechazo=0.8,
        bootstrap=20,
    )

    assert resultado["rechazo"] == {
        "umbral": 0.8,
        "cobertura": 0.5,
        "n_aceptadas": 1,
        "n_rechazadas": 1,
        "riesgo_error_aceptadas": 0.0,
    }


def test_evaluar_checkpoint_incluye_etiquetas_reales_del_test(tmp_path, monkeypatch):
    torch = pytest.importorskip("torch")
    pytest.importorskip("torchvision")

    class ModeloConstante(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.logits = torch.nn.Parameter(torch.tensor([2.0, 0.0]))

        def forward(self, imagenes):
            return self.logits.expand(imagenes.shape[0], -1)

    modelo = ModeloConstante()
    monkeypatch.setattr(
        "src.vision.inference.crear_modelo",
        lambda _arquitectura, _num_clases: ModeloConstante(),
    )
    checkpoint = tmp_path / "modelo.pt"
    torch.save(
        {
            "architecture": "resnet18",
            "classes": ["POTA", "MERLUZA"],
            "state_dict": modelo.state_dict(),
            "temperature": 1.0,
            "threshold": None,
        },
        checkpoint,
    )
    Image.new("RGB", (16, 16)).save(tmp_path / "test.png")
    metadata = pd.DataFrame(
        [
            {
                "image_id": "train",
                "file_path": "unused-train.png",
                "species_label": "POTA",
                "specimen_id": "specimen-train",
                "session_id": "session-train",
            },
            {
                "image_id": "validation",
                "file_path": "unused-validation.png",
                "species_label": "MERLUZA",
                "specimen_id": "specimen-validation",
                "session_id": "session-validation",
            },
            {
                "image_id": "test",
                "file_path": "test.png",
                "species_label": "POTA",
                "specimen_id": "specimen-test",
                "session_id": "session-test",
            },
        ]
    )
    split = pd.DataFrame(
        {
            "image_id": ["train", "validation", "test"],
            "split": ["train", "validation", "test"],
            "group_id": ["G1", "G2", "G3"],
            "specimen_id": ["specimen-train", "specimen-validation", "specimen-test"],
            "session_id": ["session-train", "session-validation", "session-test"],
        }
    )

    resultado = evaluar_checkpoint(metadata, split, tmp_path, checkpoint)

    assert resultado["metrics"]["n"] == 1
    assert resultado["metrics"]["accuracy"] == 1.0
