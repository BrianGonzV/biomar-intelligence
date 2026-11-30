"""Grad-CAM para backbones ResNet18 y EfficientNet-B0 de Torchvision."""

from __future__ import annotations

import numpy as np


def generar_mapa(modelo, tensor, indice_clase: int) -> np.ndarray:
    """Devuelve matriz Grad-CAM normalizada 0..1 para una imagen y clase."""
    import torch

    if hasattr(modelo, "layer4"):
        capa = modelo.layer4[-1]
    elif hasattr(modelo, "features"):
        capa = modelo.features[-1]
    else:
        raise ValueError("Backbone no compatible con Grad-CAM.")
    activaciones, gradientes = [], []
    handle_f = capa.register_forward_hook(lambda _m, _i, out: activaciones.append(out))
    handle_b = capa.register_full_backward_hook(
        lambda _m, _gi, go: gradientes.append(go[0])
    )
    try:
        modelo.zero_grad(set_to_none=True)
        logits = modelo(tensor)
        logits[0, indice_clase].backward()
        acts, grads = activaciones[-1], gradientes[-1]
        pesos = grads.mean(dim=(2, 3), keepdim=True)
        mapa = torch.relu((pesos * acts).sum(dim=1, keepdim=True))
        mapa = torch.nn.functional.interpolate(
            mapa, size=tensor.shape[-2:], mode="bilinear", align_corners=False
        )
        mapa = mapa[0, 0].detach().cpu().numpy()
        maximo = float(mapa.max())
        return mapa / maximo if maximo > 0 else mapa
    finally:
        handle_f.remove()
        handle_b.remove()


def generar_gradcam(modelo, tensor, clase: str, ruta_modelo) -> dict:
    """Devuelve metadatos del mapa. El heatmap solo se escribe si caller lo solicita."""
    modelo.zero_grad(set_to_none=True)
    logits = modelo(tensor)
    indice = int(logits.argmax(1).item())
    heatmap = generar_mapa(modelo, tensor, indice)
    return {
        "clase": clase,
        "height": int(heatmap.shape[0]),
        "width": int(heatmap.shape[1]),
        "heatmap": heatmap.tolist(),
        "metodo": "Grad-CAM",
        "modelo": str(ruta_modelo),
    }
