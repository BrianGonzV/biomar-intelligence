"""Entrenamiento de ResNet18/EfficientNet-B0 con fases de transfer learning."""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from PIL import Image
from sklearn.metrics import f1_score

from src.vision.augmentations import crear_transformaciones
from src.vision.calibration import ajustar_temperature
from src.vision.inference import crear_modelo
from src.vision.schemas import MetadataImagen


def _validar_clases_entrenables(etiquetas) -> None:
    ruta_catalogo = Path(__file__).resolve().parents[2] / "configs/vision_clases.yaml"
    catalogo = yaml.safe_load(ruta_catalogo.read_text(encoding="utf-8"))
    clases = {clase["id"] for clase in catalogo["clases"]}
    rechazo = catalogo["rechazo"]["id"]
    if rechazo in clases:
        raise ValueError("El catálogo no puede declarar la salida de rechazo como clase.")
    no_entrenables = {str(etiqueta).upper() for etiqueta in etiquetas} - clases
    if no_entrenables:
        raise ValueError(
            "El split contiene etiquetas de rechazo o fuera del catálogo entrenable: "
            + ", ".join(sorted(no_entrenables))
        )


def _calcular_pesos_clase(etiquetas: list[str], clases: list[str]) -> np.ndarray:
    conteos = pd.Series(etiquetas).value_counts()
    faltantes = set(clases) - set(conteos.index)
    if faltantes:
        raise ValueError(
            "Faltan ejemplos de entrenamiento para clases: "
            + ", ".join(sorted(faltantes))
        )
    return np.asarray(
        [len(etiquetas) / (len(clases) * conteos[clase]) for clase in clases],
        dtype=np.float32,
    )


def entrenar(
    metadata: pd.DataFrame,
    split: pd.DataFrame,
    raiz: Path,
    salida: Path,
    *,
    arquitectura: str = "resnet18",
    epocas_cabeza: int = 5,
    epocas_ajuste: int = 10,
    batch_size: int = 16,
    semilla: int = 42,
    pretrained: bool = True,
    paciencia: int = 4,
    umbral_rechazo: float | None = None,
    tamano: int = 224,
    intensidad_aumento: float = 1.0,
    lr_cabeza: float = 1e-4,
    lr_backbone: float = 1e-5,
    weight_decay: float = 1e-4,
) -> dict:
    """Ajusta primero cabeza congelando backbone y luego afina capas completas.

    Solo consume archivos `autorizada_para_modelado` ya auditados y un split
    independiente con train/validation/test. El test no interviene en el ajuste.
    """
    _validar_clases_entrenables(metadata["species_label"].unique())
    try:
        import torch
        from torch import nn
        from torch.utils.data import DataLoader, Dataset
        from torchvision import models
    except Exception as exc:
        raise RuntimeError(
            "Requiere el extra vision: torch, torchvision y albumentations."
        ) from exc
    from src.vision.dataset import validar_no_fuga

    validar_no_fuga(split)
    if set(split.split) != {"train", "validation", "test"}:
        raise ValueError("El split debe contener train, validation y test.")
    datos = metadata.merge(
        split[["image_id", "split"]], on="image_id", validate="one_to_one"
    )
    autorizaciones = [
        MetadataImagen.model_validate(fila).autorizada_para_modelado
        for fila in metadata.to_dict("records")
    ]
    if not all(autorizaciones):
        raise ValueError(
            "El dataset incluye archivos sin autorización, licencia o calidad confirmadas."
        )
    if umbral_rechazo is not None and not 0 <= umbral_rechazo <= 1:
        raise ValueError("umbral_rechazo debe estar entre 0 y 1.")
    if min(epocas_cabeza, epocas_ajuste, batch_size, paciencia, tamano) < 1:
        raise ValueError("Épocas, batch_size, paciencia y tamaño deben ser positivos.")
    if min(lr_cabeza, lr_backbone, weight_decay) <= 0:
        raise ValueError("Las tasas de aprendizaje y weight_decay deben ser positivos.")
    clases = sorted(datos.loc[datos.split.eq("train"), "species_label"].unique())
    if len(clases) < 2:
        raise ValueError("Entrenamiento requiere dos o más clases.")
    indice_clase = {nombre: i for i, nombre in enumerate(clases)}
    transform_train, transform_eval = crear_transformaciones(tamano, intensidad_aumento)
    torch.manual_seed(semilla)
    np.random.seed(semilla)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    etiquetas_entrenamiento = datos.loc[
        datos.split.eq("train"), "species_label"
    ].tolist()
    pesos_clase = torch.tensor(
        _calcular_pesos_clase(etiquetas_entrenamiento, clases),
        dtype=torch.float32,
        device=device,
    )

    class Imagenes(Dataset):
        def __init__(self, subset, training):
            self.frame = subset.reset_index(drop=True)
            self.transform = transform_train if training else transform_eval

        def __len__(self):
            return len(self.frame)

        def __getitem__(self, i):
            row = self.frame.iloc[i]
            path = Path(raiz) / row.file_path
            with Image.open(path) as im:
                array = np.asarray(im.convert("RGB"))
            return self.transform(image=array)["image"], indice_clase[row.species_label]

    loaders, tamanos = {}, {}
    for parte in ("train", "validation"):
        subset = datos.loc[datos.split.eq(parte)]
        if subset.empty:
            raise ValueError(f"La partición {parte} está vacía.")
        dataset = Imagenes(subset, parte == "train")
        loaders[parte] = DataLoader(
            dataset, batch_size=batch_size, shuffle=parte == "train", num_workers=0
        )
        tamanos[parte] = len(dataset)

    if pretrained:
        pesos = (
            models.ResNet18_Weights.DEFAULT
            if arquitectura == "resnet18"
            else models.EfficientNet_B0_Weights.DEFAULT
        )
        modelo = (
            models.resnet18(weights=pesos)
            if arquitectura == "resnet18"
            else models.efficientnet_b0(weights=pesos)
        )
        if arquitectura == "resnet18":
            modelo.fc = nn.Linear(modelo.fc.in_features, len(clases))
        elif arquitectura == "efficientnet_b0":
            modelo.classifier[-1] = nn.Linear(
                modelo.classifier[-1].in_features, len(clases)
            )
        else:
            raise ValueError("arquitectura debe ser resnet18 o efficientnet_b0")
    else:
        modelo = crear_modelo(arquitectura, len(clases))
    modelo = modelo.to(device)
    if arquitectura == "resnet18":
        parametros_cabeza = list(modelo.fc.parameters())
        es_cabeza = lambda nombre: nombre.startswith("fc.")
    elif arquitectura == "efficientnet_b0":
        parametros_cabeza = list(modelo.classifier.parameters())
        es_cabeza = lambda nombre: nombre.startswith("classifier.")
    else:
        raise ValueError("arquitectura debe ser resnet18 o efficientnet_b0")

    def entrenable(nombre):
        if es_cabeza(nombre):
            return True
        if arquitectura == "resnet18":
            return nombre.startswith(("layer3.", "layer4."))
        return nombre.startswith(("features.6.", "features.7."))

    for nombre, param in modelo.named_parameters():
        param.requires_grad = es_cabeza(nombre)

    perdida = nn.CrossEntropyLoss(weight=pesos_clase, label_smoothing=0.05)
    historial, mejor_estado, mejor_loss = (
        [],
        copy.deepcopy(modelo.state_dict()),
        float("inf"),
    )

    def ejecutar_fase(nombre, epocas, fine_tune):
        nonlocal mejor_estado, mejor_loss
        if fine_tune:
            for nombre_param, param in modelo.named_parameters():
                param.requires_grad = entrenable(nombre_param)
            cabeza_ids = {id(param) for param in parametros_cabeza}
            grupo_base = [
                param
                for param in modelo.parameters()
                if param.requires_grad and id(param) not in cabeza_ids
            ]
            grupos = [
                {"params": grupo_base, "lr": lr_backbone},
                {"params": parametros_cabeza, "lr": lr_cabeza},
            ]
        else:
            grupos = [{"params": parametros_cabeza, "lr": lr_cabeza}]
        optimizador = torch.optim.AdamW(grupos, weight_decay=weight_decay)
        espera = 0
        for epoca in range(epocas):
            registro = {"fase": nombre, "epoca": epoca + 1}
            for parte in ("train", "validation"):
                modelo.train(parte == "train")
                if parte == "train":
                    for modulo in modelo.modules():
                        if isinstance(
                            modulo, nn.modules.batchnorm._BatchNorm
                        ) and not any(
                            parametro.requires_grad for parametro in modulo.parameters()
                        ):
                            modulo.eval()
                suma = correctos = total = 0
                for imagenes, etiquetas in loaders[parte]:
                    imagenes, etiquetas = imagenes.to(device), etiquetas.to(device)
                    optimizador.zero_grad(set_to_none=True)
                    with torch.set_grad_enabled(parte == "train"):
                        logits = modelo(imagenes)
                        loss = perdida(logits, etiquetas)
                        if parte == "train":
                            loss.backward()
                            optimizador.step()
                    suma += loss.item() * len(etiquetas)
                    correctos += (logits.argmax(1) == etiquetas).sum().item()
                    total += len(etiquetas)
                registro[f"{parte}_loss"] = suma / max(total, 1)
                registro[f"{parte}_accuracy"] = correctos / max(total, 1)
            historial.append(registro)
            val_loss = registro["validation_loss"]
            if val_loss < mejor_loss:
                mejor_loss = val_loss
                mejor_estado = copy.deepcopy(modelo.state_dict())
                espera = 0
            else:
                espera += 1
            if espera >= paciencia:
                break

    ejecutar_fase("cabeza_congelada", epocas_cabeza, False)
    ejecutar_fase("fine_tuning", epocas_ajuste, True)
    modelo.load_state_dict(mejor_estado)
    modelo.eval()
    logits_validacion, etiquetas_validacion, predicciones_validacion = [], [], []
    with torch.inference_mode():
        for imagenes, etiquetas in loaders["validation"]:
            logits = modelo(imagenes.to(device)).cpu().numpy()
            logits_validacion.extend(logits)
            predicciones_validacion.extend(logits.argmax(axis=1).tolist())
            etiquetas_validacion.extend(etiquetas.numpy())
    calibracion = ajustar_temperature(
        np.asarray(logits_validacion), np.asarray(etiquetas_validacion)
    )
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    hashes = []
    # El ajuste y el manifiesto de contenido no abren imágenes del test reservado.
    ajuste = datos.loc[datos.split.eq("train")].sort_values("image_id")
    for row in ajuste.itertuples(index=False):
        digest = hashlib.sha256((Path(raiz) / row.file_path).read_bytes()).hexdigest()
        hashes.append((row.image_id, row.species_label, row.annotation_status, digest))
    dataset_hash = hashlib.sha256(repr(hashes).encode("utf-8")).hexdigest()
    model_id = f"{arquitectura}-{dataset_hash[:12]}"
    macro_f1_validacion = float(
        f1_score(
            etiquetas_validacion,
            predicciones_validacion,
            labels=list(range(len(clases))),
            average="macro",
            zero_division=0,
        )
    )
    torch.save(
        {
            "architecture": arquitectura,
            "classes": clases,
            "state_dict": modelo.cpu().state_dict(),
            "temperature": calibracion["temperature"],
            "calibration": calibracion,
            "threshold": umbral_rechazo,
            "model_id": model_id,
            "dataset_sha256": dataset_hash,
            "image_size": tamano,
            "training": {
                "seed": semilla,
                "pretrained": pretrained,
                "image_size": tamano,
                "augmentation_intensity": intensidad_aumento,
                "learning_rate_head": lr_cabeza,
                "learning_rate_backbone": lr_backbone,
                "weight_decay": weight_decay,
                "class_weighting": "balanced_inverse_frequency",
                "class_weights": {
                    clase: float(peso)
                    for clase, peso in zip(clases, pesos_clase.cpu().tolist())
                },
                "fine_tuned_stages": ["layer3", "layer4"]
                if arquitectura == "resnet18"
                else ["features.6", "features.7"],
                "historial": historial,
                "best_validation_loss": mejor_loss,
                "validation_macro_f1": macro_f1_validacion,
                "annotation_status_counts": {
                    str(k): int(v)
                    for k, v in metadata.annotation_status.value_counts().items()
                },
                "capture_date_source_counts": {
                    str(k): int(v)
                    for k, v in metadata.capture_date_source.fillna("missing")
                    .value_counts()
                    .items()
                },
                "split_counts": {
                    str(k): int(v) for k, v in datos.split.value_counts().items()
                },
            },
        },
        salida,
    )
    return {
        "model_id": model_id,
        "checkpoint": str(salida),
        "historial": historial,
        "validation_macro_f1": macro_f1_validacion,
        "validation_loss": mejor_loss,
        "device": str(device),
        "clases": clases,
        "split_counts": tamanos,
    }
