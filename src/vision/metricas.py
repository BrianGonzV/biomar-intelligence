"""Métricas de clasificación visual, sin fijar umbrales ni resultados reales."""

from collections import Counter
from collections.abc import Sequence

from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, recall_score

from src.vision.metadatos import cargar_catalogo

ETIQUETA_RECHAZO = "no_identificable"


def _validar_etiquetas(
    reales: Sequence[str], predichas: Sequence[str], etiquetas: Sequence[str]
) -> list[str]:
    if not reales or len(reales) != len(predichas):
        raise ValueError("Las etiquetas reales y predichas deben tener igual longitud positiva.")
    if len(etiquetas) != len(set(etiquetas)):
        raise ValueError("etiquetas no puede contener valores repetidos.")
    permitidas = cargar_catalogo() | {ETIQUETA_RECHAZO}
    desconocidas = (set(reales) | set(predichas) | set(etiquetas)) - permitidas
    if desconocidas:
        raise ValueError(
            "Hay etiquetas fuera del catálogo: " + ", ".join(sorted(desconocidas))
        )
    return list(etiquetas)


def evaluar_clasificacion(
    reales: Sequence[str],
    predichas: Sequence[str],
    *,
    etiquetas: Sequence[str] | None = None,
) -> dict:
    """Calcula métricas para un test fijo, sin elegir umbrales de aceptación."""
    etiquetas = list(etiquetas or sorted(cargar_catalogo() | {ETIQUETA_RECHAZO}))
    etiquetas = _validar_etiquetas(reales, predichas, etiquetas)
    matriz = confusion_matrix(reales, predichas, labels=etiquetas).tolist()
    recall_clase = recall_score(
        reales, predichas, labels=etiquetas, average=None, zero_division=0
    )
    return {
        "n_imagenes": len(reales),
        "etiquetas": etiquetas,
        "exactitud": float(accuracy_score(reales, predichas)),
        "macro_f1": float(
            f1_score(
                reales, predichas, labels=etiquetas, average="macro", zero_division=0
            )
        ),
        "macro_recall": float(
            recall_score(
                reales, predichas, labels=etiquetas, average="macro", zero_division=0
            )
        ),
        "recall_por_clase": dict(zip(etiquetas, recall_clase, strict=True)),
        "matriz_confusion": {
            "filas_reales": etiquetas,
            "columnas_predichas": etiquetas,
            "valores": matriz,
        },
        "riesgos": resumir_riesgos(reales, predichas),
    }


def resumir_riesgos(reales: Sequence[str], predichas: Sequence[str]) -> dict[str, int]:
    """Cuenta tipos de error; la severidad y umbrales requieren aprobación humana."""
    _validar_etiquetas(
        reales,
        predichas,
        sorted(cargar_catalogo() | {ETIQUETA_RECHAZO}),
    )
    riesgos = Counter(
        {
            "entrada_fuera_catalogo_aceptada_como_especie": 0,
            "especie_equivocada_aceptada": 0,
            "ejemplar_identificable_rechazado": 0,
            "imagen_dificil_rechazada_correctamente": 0,
        }
    )
    for real, predicha in zip(reales, predichas, strict=True):
        if real == ETIQUETA_RECHAZO and predicha != ETIQUETA_RECHAZO:
            riesgos["entrada_fuera_catalogo_aceptada_como_especie"] += 1
        elif real != ETIQUETA_RECHAZO and predicha == ETIQUETA_RECHAZO:
            riesgos["ejemplar_identificable_rechazado"] += 1
        elif real != predicha:
            riesgos["especie_equivocada_aceptada"] += 1
        elif real == ETIQUETA_RECHAZO:
            riesgos["imagen_dificil_rechazada_correctamente"] += 1
    return dict(riesgos)
