"""Exportación ONNX y medición local de inferencia."""

from __future__ import annotations

import time
from pathlib import Path


def exportar_onnx(modelo, destino: Path, *, tamano: int = 224) -> Path:
    try:
        import onnx  # noqa: F401
        import torch
    except ImportError as exc:
        raise RuntimeError(
            "Instala torch y onnx mediante `uv sync --extra vision`."
        ) from exc
    modelo = modelo.eval().cpu()
    muestra = torch.zeros(1, 3, tamano, tamano)
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        modelo,
        muestra,
        destino,
        input_names=["image"],
        output_names=["logits"],
        dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
    )
    return destino


def medir_onnx(ruta: Path, *, repeticiones: int = 100, tamano: int = 224) -> dict:
    try:
        import numpy as np
        import onnxruntime as ort
    except ImportError as exc:
        raise RuntimeError(
            "Instala onnxruntime mediante `uv sync --extra vision`."
        ) from exc
    ruta = Path(ruta)
    muestra = np.zeros((1, 3, tamano, tamano), dtype=np.float32)
    disponibles = ort.get_available_providers()
    proveedores = ["CPUExecutionProvider"]
    if "CUDAExecutionProvider" in disponibles:
        proveedores.insert(0, "CUDAExecutionProvider")
    mediciones = []
    for proveedor in proveedores:
        sesion = ort.InferenceSession(
            str(ruta), providers=[proveedor, "CPUExecutionProvider"]
        )
        entrada = sesion.get_inputs()[0].name
        sesion.run(None, {entrada: muestra})
        tiempos = []
        for _ in range(repeticiones):
            inicio = time.perf_counter()
            sesion.run(None, {entrada: muestra})
            tiempos.append((time.perf_counter() - inicio) * 1000)
        mediciones.append(
            {
                "proveedor_solicitado": proveedor,
                "proveedores_activos": sesion.get_providers(),
                "n": repeticiones,
                "latencia_promedio_ms": float(np.mean(tiempos)),
                "latencia_p50_ms": float(np.percentile(tiempos, 50)),
                "latencia_p95_ms": float(np.percentile(tiempos, 95)),
            }
        )
    return {
        "tamano_modelo_bytes": ruta.stat().st_size,
        "hardware": __import__("platform").platform(),
        "mediciones": mediciones,
    }
