"""Baselines visuales: clase mayoritaria, embeddings congelados y CLIP opcional."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score


def _rutas(tabla: pd.DataFrame, raiz: Path):
    for row in tabla.itertuples(index=False):
        with Image.open(Path(raiz) / row.file_path) as image:
            yield row, image.convert("RGB").copy()


def baseline_mayoritario(metadata: pd.DataFrame, split: pd.DataFrame) -> dict:
    datos = metadata.merge(
        split[["image_id", "split"]], on="image_id", validate="one_to_one"
    )
    train = datos.loc[datos.split.eq("train"), "species_label"]
    test = datos.loc[datos.split.eq("test")]
    if train.empty or test.empty:
        raise ValueError("Falta train o test en el split.")
    clase = str(train.mode().iloc[0])
    pred = np.full(len(test), clase)
    return {
        "modelo": "mayoritario",
        "clase": clase,
        "n_test": len(test),
        "accuracy": float(accuracy_score(test.species_label, pred)),
        "macro_f1": float(
            f1_score(test.species_label, pred, average="macro", zero_division=0)
        ),
        "limitacion": "baseline; métrica de test descriptiva, no entrenamiento",
    }


def evaluar_embeddings(
    metadata: pd.DataFrame,
    split: pd.DataFrame,
    raiz: Path,
    *,
    arquitectura: str = "resnet18",
    semilla: int = 42,
) -> dict:
    """Ajusta logística sobre embeddings congelados de ImageNet; no modifica el backbone."""
    try:
        import torch
        from torchvision import models, transforms
    except Exception as exc:
        raise RuntimeError("Requiere torch y torchvision.") from exc
    datos = metadata.merge(
        split[["image_id", "split"]], on="image_id", validate="one_to_one"
    )
    train, test = datos[datos.split.eq("train")], datos[datos.split.eq("test")]
    if train.empty or test.empty:
        raise ValueError("Falta train o test.")
    if arquitectura != "resnet18":
        raise ValueError("El baseline implementado usa embeddings ResNet18 congelados.")
    backbone = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    backbone.fc = torch.nn.Identity()
    backbone.eval()
    prep = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )

    def codificar(frame):
        vectors = []
        for _, image in _rutas(frame, raiz):
            with torch.inference_mode():
                vectors.append(backbone(prep(image).unsqueeze(0)).squeeze(0).numpy())
        return np.stack(vectors)

    x_train, x_test = codificar(train), codificar(test)
    modelo = LogisticRegression(
        max_iter=2000, class_weight="balanced", random_state=semilla
    )
    modelo.fit(x_train, train.species_label)
    pred = modelo.predict(x_test)
    return {
        "modelo": "resnet18_embeddings_logistic_regression",
        "n_train": len(train),
        "n_test": len(test),
        "accuracy": float(accuracy_score(test.species_label, pred)),
        "macro_f1": float(
            f1_score(test.species_label, pred, average="macro", zero_division=0)
        ),
        "predicciones": pred.tolist(),
    }


def evaluar_clip_zero_shot(
    metadata: pd.DataFrame,
    split: pd.DataFrame,
    raiz: Path,
    *,
    modelo_nombre: str = "ViT-B-32",
    pesos: str = "laion2b_s34b_b79k",
) -> dict:
    """CLIP zero-shot opcional; la obtención de pesos requiere red o caché local."""
    try:
        import open_clip
        import torch
    except ImportError as exc:
        raise RuntimeError(
            "Instala open_clip_torch para ejecutar el baseline CLIP."
        ) from exc
    datos = metadata.merge(
        split[["image_id", "split"]], on="image_id", validate="one_to_one"
    )
    test = datos.loc[datos.split.eq("test")]
    clases = sorted(datos.loc[datos.split.eq("train"), "species_label"].unique())
    modelo, _, preprocess = open_clip.create_model_and_transforms(
        modelo_nombre, pretrained=pesos
    )
    tokenizer = open_clip.get_tokenizer(modelo_nombre)
    modelo.eval()
    with torch.inference_mode():
        textos = modelo.encode_text(tokenizer([f"a photo of {c}" for c in clases]))
        textos = textos / textos.norm(dim=-1, keepdim=True)
        predicciones = []
        for _, image in _rutas(test, raiz):
            imagen = preprocess(image).unsqueeze(0)
            vector = modelo.encode_image(imagen)
            vector = vector / vector.norm(dim=-1, keepdim=True)
            predicciones.append(clases[int((100 * vector @ textos.T).argmax(1).item())])
    return {
        "modelo": "clip_zero_shot",
        "clases": clases,
        "n_test": len(test),
        "accuracy": float(accuracy_score(test.species_label, predicciones)),
        "macro_f1": float(
            f1_score(test.species_label, predicciones, average="macro", zero_division=0)
        ),
        "predicciones": predicciones,
        "limitacion": "pesos pretrained externos; verificar licencia y registrar origen",
    }
