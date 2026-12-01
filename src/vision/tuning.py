"""Búsqueda de hiperparámetros limitada a train/validation."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

import optuna
import pandas as pd

from src.vision.training import entrenar


def buscar_hiperparametros(
    metadata: pd.DataFrame,
    split: pd.DataFrame,
    raiz: Path,
    salida: Path,
    *,
    arquitectura: str = "resnet18",
    trials: int = 12,
    semilla: int = 42,
    epocas_cabeza: int = 3,
    epocas_ajuste: int = 5,
) -> dict:
    """Optimiza macro-F1 de validación; nunca usa predicciones ni etiquetas de test."""
    if trials < 1:
        raise ValueError("trials debe ser positivo.")
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    sampler = optuna.samplers.TPESampler(seed=semilla)
    estudio = optuna.create_study(
        direction="maximize", sampler=sampler, study_name=f"vision_{arquitectura}"
    )

    def objetivo(trial):
        params = {
            "tamano": trial.suggest_categorical("tamano", [224, 288]),
            "intensidad_aumento": trial.suggest_float("intensidad_aumento", 0.25, 1.0),
            "lr_cabeza": trial.suggest_float("lr_cabeza", 1e-5, 1e-3, log=True),
            "lr_backbone": trial.suggest_float("lr_backbone", 1e-6, 1e-4, log=True),
            "weight_decay": trial.suggest_float("weight_decay", 1e-6, 1e-3, log=True),
        }
        with tempfile.TemporaryDirectory(prefix="biomar-vision-trial-") as temporal:
            resultado = entrenar(
                metadata,
                split,
                raiz,
                Path(temporal) / "modelo.pt",
                arquitectura=arquitectura,
                epocas_cabeza=epocas_cabeza,
                epocas_ajuste=epocas_ajuste,
                semilla=semilla,
                pretrained=True,
                **params,
            )
        trial.set_user_attr("validation_loss", resultado["validation_loss"])
        return float(resultado["validation_macro_f1"])

    estudio.optimize(objetivo, n_trials=trials)
    tabla = estudio.trials_dataframe()
    tabla.to_csv(salida / f"optuna_{arquitectura}.csv", index=False)
    resultado = {
        "architecture": arquitectura,
        "selection_metric": "validation_macro_f1",
        "best_validation_macro_f1": float(estudio.best_value),
        "best_parameters": estudio.best_params,
        "trials": trials,
        "seed": semilla,
        "test_used_for_selection": False,
    }
    (salida / f"seleccion_{arquitectura}.json").write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--architecture", choices=["resnet18", "efficientnet_b0"], default="resnet18"
    )
    parser.add_argument("--trials", type=int, default=12)
    parser.add_argument(
        "--metadata", type=Path, default=Path("data/raw/images/metadata.csv")
    )
    parser.add_argument(
        "--split", type=Path, default=Path("data/splits/vision_split.csv")
    )
    parser.add_argument("--images", type=Path, default=Path("data/raw/images"))
    parser.add_argument("--output", type=Path, default=Path("eval/vision"))
    args = parser.parse_args()
    from src.vision.dataset import cargar_metadata

    split = pd.read_csv(args.split)
    metadata = cargar_metadata(args.metadata)
    ids_split = set(split["image_id"])
    ids_metadata = set(metadata["image_id"])
    if ids_split - ids_metadata:
        raise ValueError(
            "El split referencia imágenes ausentes del metadata: "
            + ", ".join(sorted(ids_split - ids_metadata))
        )
    metadata = metadata.loc[metadata["image_id"].isin(ids_split)].copy()
    resultado = buscar_hiperparametros(
        metadata,
        split,
        args.images,
        args.output,
        arquitectura=args.architecture,
        trials=args.trials,
    )
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
