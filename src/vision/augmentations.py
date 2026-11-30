"""Transformaciones reproducibles para entrenamiento y evaluación de imágenes."""


def crear_transformaciones(tamano: int = 224, intensidad: float = 1.0):
    """Devuelve transforms Albumentations; falla claramente si falta el extra vision."""
    try:
        import albumentations as A
        from albumentations.pytorch import ToTensorV2
    except ImportError as exc:
        raise RuntimeError(
            "Instala las dependencias opcionales con `uv sync --extra vision`."
        ) from exc
    if not 0 <= intensidad <= 1:
        raise ValueError("La intensidad de augmentación debe estar entre 0 y 1.")
    entrenamiento = A.Compose(
        [
            A.Resize(height=tamano, width=tamano),
            A.HorizontalFlip(p=0.5),
            A.RandomBrightnessContrast(p=0.4 * intensidad),
            A.Rotate(limit=12 * intensidad, p=0.4 * intensidad),
            A.Normalize(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)),
            ToTensorV2(),
        ]
    )
    evaluacion = A.Compose(
        [
            A.Resize(height=tamano, width=tamano),
            A.Normalize(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)),
            ToTensorV2(),
        ]
    )
    return entrenamiento, evaluacion
