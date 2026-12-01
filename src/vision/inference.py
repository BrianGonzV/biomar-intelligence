"""Contrato de inferencia visual con validación defensiva y carga opcional de Torch."""

from __future__ import annotations

import hashlib
import io
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

from src.vision.calibration import softmax
from src.vision.schemas import ElementoTopK, ResultadoIdentificacion

RAIZ = Path(__file__).resolve().parents[2]
RUTA_MODELO = RAIZ / "eval/vision/modelo.pt"
MAX_BYTES = 20 * 1024 * 1024
MAX_PIXELS = 40_000_000
FORMATOS_MIME = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}


def _leer_entrada(imagen, mime_type: str | None = None) -> tuple[bytes, str]:
    esperado_por_extension = None
    if isinstance(imagen, (bytes, bytearray)):
        contenido = bytes(imagen)
    elif hasattr(imagen, "read"):
        mime_type = mime_type or getattr(imagen, "type", None)
        nombre = getattr(imagen, "name", "")
        esperado_por_extension = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
        }.get(Path(nombre).suffix.lower())
        if hasattr(imagen, "seek"):
            imagen.seek(0)
        contenido = imagen.read(MAX_BYTES + 1)
    elif isinstance(imagen, (str, Path)):
        ruta = Path(imagen)
        if ruta.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            raise ValueError("extension_invalida")
        esperado_por_extension = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
        }[ruta.suffix.lower()]
        with ruta.open("rb") as stream:
            contenido = stream.read(MAX_BYTES + 1)
    else:
        raise ValueError("tipo_de_entrada_invalido")
    if not contenido:
        raise ValueError("entrada_vacia")
    if len(contenido) > MAX_BYTES:
        raise ValueError("archivo_demasiado_grande")
    try:
        with Image.open(io.BytesIO(contenido)) as original:
            formato = original.format
            if original.width * original.height > MAX_PIXELS:
                raise ValueError("demasiados_pixeles")
            original.verify()
        if formato not in FORMATOS_MIME:
            raise ValueError("mime_no_admitido")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValueError("imagen_corrupta") from exc
    detectado = FORMATOS_MIME[formato]
    if mime_type and mime_type != detectado:
        raise ValueError("mime_no_coincide_con_contenido")
    if esperado_por_extension and esperado_por_extension != detectado:
        raise ValueError("extension_no_coincide_con_contenido")
    return contenido, detectado


def crear_modelo(arquitectura: str, num_clases: int):
    """Construye backbone Torch sin descargar pesos de red automáticamente."""
    try:
        from torchvision import models
    except (ImportError, RuntimeError, OSError) as exc:
        raise RuntimeError("Instala el extra vision (torch y torchvision).") from exc
    if arquitectura == "resnet18":
        modelo = models.resnet18(weights=None)
        modelo.fc = __import__("torch").nn.Linear(modelo.fc.in_features, num_clases)
    elif arquitectura == "efficientnet_b0":
        modelo = models.efficientnet_b0(weights=None)
        torch = __import__("torch")
        modelo.classifier[-1] = torch.nn.Linear(
            modelo.classifier[-1].in_features, num_clases
        )
    else:
        raise ValueError(f"Arquitectura no admitida: {arquitectura}")
    return modelo


def _decidir_salida(
    principal: str, confianza: float, umbral: float | None
) -> tuple[str | None, str]:
    if umbral is not None and not 0 <= float(umbral) <= 1:
        raise ValueError("El umbral de rechazo debe estar entre 0 y 1.")
    if principal.upper() == "NO_IDENTIFICABLE" or umbral is None:
        return None, "no_identificable"
    if confianza < float(umbral):
        return None, "no_identificable"
    return principal, "ok"


@lru_cache(maxsize=2)
def _cargar_modelo(ruta_str: str, mtime_ns: int):
    import torch

    paquete = torch.load(ruta_str, map_location="cpu", weights_only=True)
    modelo = crear_modelo(paquete["architecture"], len(paquete["classes"]))
    modelo.load_state_dict(paquete["state_dict"])
    modelo.eval()
    return modelo, paquete


def identificar_especie(
    imagen,
    *,
    mime_type: str | None = None,
    top_k: int = 3,
    model_path: str | Path = RUTA_MODELO,
    threshold: float | None = None,
    gradcam: bool = False,
) -> ResultadoIdentificacion:
    """Identifica una imagen validada. El rechazo por score no es detector OOD probado.

    Entrada admite bytes, file-like o ruta. La predicción necesita un checkpoint
    generado por entrenamiento con architecture, classes, state_dict, temperature,
    model_id y threshold. Sin artefacto devuelve `modelo_no_cargado`.
    """
    if threshold is not None and not 0 <= threshold <= 1:
        raise ValueError("threshold debe estar entre 0 y 1.")
    ruta = Path(model_path)
    model_id = None
    try:
        contenido, _mime = _leer_entrada(imagen, mime_type=mime_type)
    except ValueError as exc:
        return ResultadoIdentificacion(estado="noevaluable", advertencias=[str(exc)])
    digest = hashlib.sha256(contenido).hexdigest()
    try:
        paquete = _cargar_modelo(str(ruta.resolve()), ruta.stat().st_mtime_ns)
        modelo, metadatos = paquete
        model_id = metadatos.get("model_id")
    except FileNotFoundError:
        return ResultadoIdentificacion(
            estado="modelo_no_cargado",
            image_sha256=digest,
            advertencias=[f"No se encontró el checkpoint visual: {ruta}"],
        )
    except Exception as exc:  # noqa: BLE001 - checkpoint deserialization is isolated at the public API boundary.
        return ResultadoIdentificacion(
            estado="error_inferencia",
            model_id=model_id,
            image_sha256=digest,
            advertencias=[f"No se pudo cargar el modelo: {type(exc).__name__}: {exc}"],
        )
    try:
        import torch
        from torchvision import transforms

        with Image.open(io.BytesIO(contenido)) as source:
            rgb = source.convert("RGB")
        tensor = transforms.Compose(
            [
                transforms.Resize(
                    (
                        int(metadatos.get("image_size", 224)),
                        int(metadatos.get("image_size", 224)),
                    )
                ),
                transforms.ToTensor(),
                transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
            ]
        )(rgb).unsqueeze(0)
        with torch.inference_mode():
            logits = modelo(tensor).cpu().numpy()
        probs = softmax(logits, float(metadatos.get("temperature", 1.0)))[0]
        k = max(1, min(int(top_k), len(probs)))
        indices = np.argsort(probs)[::-1][:k]
        clases = metadatos["classes"]
        principal = str(clases[int(indices[0])])
        confianza = float(probs[int(indices[0])])
        umbral_modelo = metadatos.get("threshold")
        umbral = threshold if threshold is not None else umbral_modelo
        especie, estado = _decidir_salida(principal, confianza, umbral)
        visual = None
        avisos = []
        if estado == "no_identificable" and umbral is None:
            avisos.append(
                "Sin umbral de rechazo calibrado; se abstiene de identificar la especie."
            )
        elif estado == "no_identificable":
            avisos.append(
                "Rechazo por confianza bajo umbral; esto no acredita detección OOD."
            )
        if metadatos.get("temperature") is None:
            avisos.append(
                "La confianza no tiene calibración Temperature Scaling verificada."
            )
        if umbral is not None and umbral_modelo is None and threshold is not None:
            avisos.append(
                "Se aplicó el umbral proporcionado por quien llama; no está calibrado en el artefacto."
            )
        if gradcam and estado == "ok":
            try:
                from src.vision.gradcam import generar_gradcam

                visual = generar_gradcam(modelo, tensor, principal, ruta)
            except Exception as exc:  # noqa: BLE001 - Grad-CAM is optional and must not break inference.
                avisos.append(f"Grad-CAM no disponible: {type(exc).__name__}.")
        return ResultadoIdentificacion(
            especie=especie,
            confianza_calibrada=confianza,
            top_k=[
                ElementoTopK(
                    especie=str(clases[int(i)]), probabilidad=float(probs[int(i)])
                )
                for i in indices
            ],
            estado=estado,
            gradcam=visual,
            model_id=model_id,
            image_sha256=digest,
            advertencias=avisos,
        )
    except Exception as exc:  # noqa: BLE001 - isolate optional runtime errors from the public inference contract.
        return ResultadoIdentificacion(
            estado="error_inferencia",
            model_id=model_id,
            image_sha256=digest,
            advertencias=[f"Falló la inferencia: {type(exc).__name__}: {exc}"],
        )
