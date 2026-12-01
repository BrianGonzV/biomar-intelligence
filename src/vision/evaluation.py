"""Evaluación de clasificación con test independiente y métricas por condición."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from src.vision.calibration import (
    bins_fiabilidad,
    curva_cobertura_riesgo,
    error_calibracion_esperado,
    softmax,
)


def evaluar_predicciones(
    tabla: pd.DataFrame,
    *,
    y_true: str = "species_label",
    y_pred: str = "prediction",
    prob_cols: list[str] | None = None,
    umbral_rechazo: float | None = None,
    semilla: int = 42,
    bootstrap: int = 2000,
) -> dict:
    """Evalúa filas etiquetadas; si hay metadatos, desglosa por ángulo/iluminación."""
    if tabla.empty or y_true not in tabla or y_pred not in tabla:
        raise ValueError(
            "Se requieren observaciones de test con etiqueta y predicción."
        )
    labels = sorted(set(tabla[y_true]) | set(tabla[y_pred]))
    real, pred = tabla[y_true].astype(str), tabla[y_pred].astype(str)
    metricas = {
        "n": len(tabla),
        "clases": labels,
        "accuracy": float(accuracy_score(real, pred)),
        "macro_f1": float(
            f1_score(real, pred, labels=labels, average="macro", zero_division=0)
        ),
        "precision_macro": float(
            precision_score(real, pred, labels=labels, average="macro", zero_division=0)
        ),
        "recall_por_especie": recall_score(
            real, pred, labels=labels, average=None, zero_division=0
        ).tolist(),
        "classification_report": classification_report(
            real, pred, labels=labels, output_dict=True, zero_division=0
        ),
        "matriz_confusion": confusion_matrix(real, pred, labels=labels).tolist(),
    }
    rng = np.random.default_rng(semilla)
    valores = []
    unidad = (
        "group_id"
        if "group_id" in tabla
        else "image_id"
        if "image_id" in tabla
        else None
    )
    grupos = tabla[unidad].drop_duplicates().to_numpy() if unidad else None
    for _ in range(bootstrap):
        if grupos is not None:
            escogidos = rng.choice(grupos, size=len(grupos), replace=True)
            idx = np.concatenate(
                [np.flatnonzero(tabla[unidad].to_numpy() == g) for g in escogidos]
            )
        else:
            idx = rng.integers(0, len(tabla), len(tabla))
        valores.append(
            f1_score(
                real.iloc[idx],
                pred.iloc[idx],
                labels=labels,
                average="macro",
                zero_division=0,
            )
        )
    metricas["macro_f1_bootstrap_ic95"] = np.quantile(valores, [0.025, 0.975]).tolist()
    metricas["bootstrap_unit"] = unidad or "image"
    for dimension in ("angle", "lighting"):
        if dimension in tabla:
            metricas[f"por_{dimension}"] = {
                str(nombre): {
                    "n": len(grupo),
                    "accuracy": float(accuracy_score(grupo[y_true], grupo[y_pred])),
                    "macro_f1": float(
                        f1_score(
                            grupo[y_true],
                            grupo[y_pred],
                            labels=labels,
                            average="macro",
                            zero_division=0,
                        )
                    ),
                }
                for nombre, grupo in tabla.groupby(dimension, dropna=False)
            }
    if prob_cols:
        prefijo = "prob__"
        if any(not col.startswith(prefijo) for col in prob_cols):
            raise ValueError("Las columnas de probabilidad deben usar el prefijo 'prob__'.")
        clases_prob = [col[len(prefijo) :] for col in prob_cols]
        if len(set(clases_prob)) != len(clases_prob) or not set(labels).issubset(
            clases_prob
        ):
            raise ValueError(
                "Las columnas de probabilidad deben identificar todas las clases "
                "evaluadas."
            )
        p = tabla[prob_cols].to_numpy(dtype=float)
        indices = np.array([clases_prob.index(x) for x in real])
        metricas["ece_10_bins"] = error_calibracion_esperado(p, indices)
        metricas["cobertura_riesgo"] = curva_cobertura_riesgo(p, indices)
        metricas["fiabilidad_10_bins"] = bins_fiabilidad(p, indices)
        if umbral_rechazo is not None:
            if not 0 <= umbral_rechazo <= 1:
                raise ValueError("umbral_rechazo debe estar entre 0 y 1.")
            aceptadas = p.max(axis=1) >= umbral_rechazo
            predicciones = p.argmax(axis=1)
            metricas["rechazo"] = {
                "umbral": float(umbral_rechazo),
                "cobertura": float(aceptadas.mean()),
                "n_aceptadas": int(aceptadas.sum()),
                "n_rechazadas": int((~aceptadas).sum()),
                "riesgo_error_aceptadas": float(
                    (predicciones[aceptadas] != indices[aceptadas]).mean()
                )
                if aceptadas.any()
                else None,
            }
    elif umbral_rechazo is not None:
        raise ValueError("umbral_rechazo requiere columnas de probabilidad.")
    return metricas


def evaluar_abstencion_ood(
    tabla: pd.DataFrame,
    *,
    prob_cols: list[str],
    umbral_rechazo: float,
    y_true: str = "species_label",
) -> dict:
    """Mide rechazo por confianza en ejemplos conocidos y fuera del catálogo."""
    etiqueta_ood = "NO_IDENTIFICABLE"
    if tabla.empty or y_true not in tabla:
        raise ValueError("Se requiere un conjunto etiquetado de evaluación OOD.")
    if not 0 <= umbral_rechazo <= 1:
        raise ValueError("umbral_rechazo debe estar entre 0 y 1.")
    if not prob_cols or any(col not in tabla for col in prob_cols):
        raise ValueError("Se requieren columnas de probabilidad para las clases.")
    if any(not col.startswith("prob__") for col in prob_cols):
        raise ValueError("Las columnas de probabilidad deben usar el prefijo 'prob__'.")
    clases = [col.removeprefix("prob__") for col in prob_cols]
    if len(set(clases)) != len(clases) or etiqueta_ood in clases:
        raise ValueError("Las probabilidades deben identificar clases del catálogo únicas.")

    etiquetas = tabla[y_true].astype(str).to_numpy()
    fuera_catalogo = etiquetas == etiqueta_ood
    dentro_catalogo = ~fuera_catalogo
    if not fuera_catalogo.any() or not dentro_catalogo.any():
        raise ValueError(
            "El conjunto debe incluir ejemplos conocidos y etiquetados "
            "NO_IDENTIFICABLE fuera del catálogo."
        )
    desconocidas = set(etiquetas) - set(clases) - {etiqueta_ood}
    if desconocidas:
        raise ValueError(
            "Etiquetas reales no reconocidas; use las clases del modelo o "
            "NO_IDENTIFICABLE para los ejemplos OOD: "
            + ", ".join(sorted(desconocidas))
        )

    probabilidades = tabla[prob_cols].to_numpy(dtype=float)
    if not np.isfinite(probabilidades).all() or (
        (probabilidades < 0) | (probabilidades > 1)
    ).any():
        raise ValueError("Las probabilidades deben ser finitas y estar entre 0 y 1.")
    rechazadas = probabilidades.max(axis=1) < umbral_rechazo
    ood_rechazadas = int((fuera_catalogo & rechazadas).sum())
    ood_aceptadas = int((fuera_catalogo & ~rechazadas).sum())
    conocidas_rechazadas = int((dentro_catalogo & rechazadas).sum())
    conocidas_aceptadas = int((dentro_catalogo & ~rechazadas).sum())
    total_rechazadas = ood_rechazadas + conocidas_rechazadas
    return {
        "metodo": "rechazo si la máxima probabilidad es menor que el umbral",
        "umbral": float(umbral_rechazo),
        "n_ood": int(fuera_catalogo.sum()),
        "n_conocidas": int(dentro_catalogo.sum()),
        "ood_rechazadas": ood_rechazadas,
        "ood_aceptadas_indebidamente": ood_aceptadas,
        "sensibilidad_ood": ood_rechazadas / int(fuera_catalogo.sum()),
        "tasa_aceptacion_indebida_ood": ood_aceptadas / int(fuera_catalogo.sum()),
        "conocidas_rechazadas": conocidas_rechazadas,
        "conocidas_aceptadas": conocidas_aceptadas,
        "cobertura_conocidas": conocidas_aceptadas / int(dentro_catalogo.sum()),
        "precision_abstencion": (
            ood_rechazadas / total_rechazadas if total_rechazadas else None
        ),
    }


def guardar_resultados(predicciones: pd.DataFrame, salida: Path, **kwargs) -> dict:
    resultado = evaluar_predicciones(predicciones, **kwargs)
    destino = Path(salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return resultado


def evaluar_checkpoint(
    metadata: pd.DataFrame,
    split: pd.DataFrame,
    raiz: Path,
    checkpoint: Path,
    *,
    salida: Path | None = None,
    ood_metadata: pd.DataFrame | None = None,
) -> dict:
    """Aplica checkpoint al test congelado y guarda resultados reproducibles."""
    import torch
    from PIL import Image
    from torchvision import transforms

    from src.vision.dataset import validar_no_fuga
    from src.vision.inference import crear_modelo

    validar_no_fuga(split)
    if set(split.split) != {"train", "validation", "test"}:
        raise ValueError("El split debe contener train, validation y test.")
    columnas_split = [c for c in ("image_id", "split", "group_id") if c in split]
    test = metadata.merge(split[columnas_split], on="image_id", validate="one_to_one")
    test = test.loc[test.split.eq("test")].copy()
    if test.empty:
        raise ValueError("El test visual está vacío.")
    paquete = torch.load(checkpoint, map_location="cpu", weights_only=True)
    modelo = crear_modelo(paquete["architecture"], len(paquete["classes"]))
    modelo.load_state_dict(paquete["state_dict"])
    modelo.eval()
    preprocess = transforms.Compose(
        [
            transforms.Resize(
                (
                    int(paquete.get("image_size", 224)),
                    int(paquete.get("image_size", 224)),
                )
            ),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )
    predicciones = []
    for fila in test.itertuples(index=False):
        with Image.open(Path(raiz) / fila.file_path) as im:
            tensor = preprocess(im.convert("RGB")).unsqueeze(0)
        with torch.inference_mode():
            logits = modelo(tensor).cpu().numpy()
        p = softmax(logits, float(paquete["temperature"]))[0]
        clase = str(paquete["classes"][int(p.argmax())])
        registro = {
            "image_id": fila.image_id,
            "species_label": fila.species_label,
            "specimen_id": fila.specimen_id,
            "session_id": fila.session_id,
            "prediction": clase,
        }
        if hasattr(fila, "group_id"):
            registro["group_id"] = fila.group_id
        for col in ("angle", "lighting"):
            if hasattr(fila, col):
                registro[col] = getattr(fila, col)
        registro.update({f"prob__{c}": float(v) for c, v in zip(paquete["classes"], p)})
        predicciones.append(registro)
    tabla = pd.DataFrame(predicciones)
    prob_cols = [f"prob__{c}" for c in paquete["classes"]]
    metricas = evaluar_predicciones(
        tabla, prob_cols=prob_cols, umbral_rechazo=paquete.get("threshold")
    )
    predicciones_ood = None
    if ood_metadata is not None:
        requeridas_ood = {"image_id", "file_path", "species_label"}
        if not requeridas_ood.issubset(ood_metadata.columns):
            raise ValueError(
                "El metadata OOD requiere image_id, file_path y species_label."
            )
        if ood_metadata.empty or not ood_metadata.species_label.eq(
            "NO_IDENTIFICABLE"
        ).all():
            raise ValueError(
                "El conjunto OOD debe contener imágenes etiquetadas NO_IDENTIFICABLE."
            )
        if paquete.get("threshold") is None:
            raise ValueError(
                "La evaluación OOD requiere un umbral de rechazo calibrado."
            )
        predicciones_ood = []
        for fila in ood_metadata.itertuples(index=False):
            with Image.open(Path(raiz) / fila.file_path) as im:
                tensor = preprocess(im.convert("RGB")).unsqueeze(0)
            with torch.inference_mode():
                logits = modelo(tensor).cpu().numpy()
            p = softmax(logits, float(paquete["temperature"]))[0]
            registro = {
                "image_id": fila.image_id,
                "species_label": fila.species_label,
            }
            registro.update(
                {f"prob__{c}": float(v) for c, v in zip(paquete["classes"], p)}
            )
            predicciones_ood.append(registro)
        tabla_ood = pd.DataFrame(predicciones_ood)
        metricas["abstencion_ood"] = evaluar_abstencion_ood(
            pd.concat([tabla, tabla_ood], ignore_index=True),
            prob_cols=prob_cols,
            umbral_rechazo=float(paquete["threshold"]),
        )
    digest = hashlib.sha256(Path(checkpoint).read_bytes()).hexdigest()
    resultado = {
        "model_id": paquete.get("model_id"),
        "architecture": paquete["architecture"],
        "checkpoint_sha256": digest,
        "temperature": paquete.get("temperature"),
        "threshold": paquete.get("threshold"),
        "n_test": len(tabla),
        "metrics": metricas,
    }
    if salida:
        salida = Path(salida)
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_text(
            json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        tabla.to_csv(salida.with_name("predicciones_test.csv"), index=False)
        if predicciones_ood is not None:
            pd.DataFrame(predicciones_ood).to_csv(
                salida.with_name("predicciones_ood.csv"), index=False
            )
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--metadata", type=Path, default=Path("data/raw/images/metadata.csv")
    )
    parser.add_argument(
        "--split", type=Path, default=Path("data/splits/vision_split.csv")
    )
    parser.add_argument("--imagenes", type=Path, default=Path("data/raw/images"))
    parser.add_argument("--modelo", type=Path, default=Path("eval/vision/modelo.pt"))
    parser.add_argument(
        "--ood-metadata",
        type=Path,
        help="CSV externo etiquetado NO_IDENTIFICABLE con image_id y file_path.",
    )
    parser.add_argument(
        "--salida", type=Path, default=Path("eval/vision/resultados.json")
    )
    args = parser.parse_args()
    from src.vision.dataset import cargar_metadata

    if not args.metadata.is_file():
        raise SystemExit(f"No existe el metadata visual: {args.metadata}")
    metadata = cargar_metadata(args.metadata)
    if metadata.empty:
        raise SystemExit(
            "Evaluación visual bloqueada: metadata.csv no contiene imágenes. "
            "Genere metadata_template.csv y complete los datos verificables."
        )
    if not args.split.is_file():
        raise SystemExit(
            f"No existe el split visual {args.split}; ejecute la auditoría y resuelva sus bloqueos."
        )
    if not args.modelo.is_file():
        raise SystemExit(
            f"No existe el checkpoint visual {args.modelo}; no se entrenará automáticamente."
        )
    resultado = evaluar_checkpoint(
        metadata,
        pd.read_csv(args.split),
        args.imagenes,
        args.modelo,
        salida=args.salida,
        ood_metadata=(
            pd.read_csv(args.ood_metadata) if args.ood_metadata is not None else None
        ),
    )
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
