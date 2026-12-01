"""Auditoría reproducible de imágenes, duplicados y particiones sin fuga."""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, UnidentifiedImageError
from pydantic import ValidationError
from scipy.fft import dctn
from sklearn.metrics import cohen_kappa_score
from sklearn.model_selection import StratifiedGroupKFold

from src.vision.schemas import MetadataImagen

COLUMNAS_METADATA = [
    "image_id",
    "file_path",
    "species_label",
    "specimen_id",
    "session_id",
    "angle",
    "lighting",
    "source",
    "license",
    "consent_status",
    "capture_date",
    "image_quality",
]
FORMATOS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}


def cargar_metadata(ruta: Path) -> pd.DataFrame:
    """Carga y valida cada fila; informa el índice ante datos defectuosos."""
    tabla = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    faltantes = set(COLUMNAS_METADATA) - set(tabla.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas requeridas: {sorted(faltantes)}")
    errores = []
    filas = []
    for indice, registro in enumerate(tabla.to_dict("records"), start=2):
        try:
            filas.append(MetadataImagen.model_validate(registro).model_dump())
        except ValidationError as exc:
            errores.append(f"fila {indice}: {exc}")
    if errores:
        raise ValueError("Metadata inválida:\n" + "\n".join(errores))
    columnas_salida = list(
        dict.fromkeys([*tabla.columns, "capture_date_source", "quality_note"])
    )
    limpia = pd.DataFrame(filas, columns=columnas_salida)
    if limpia.image_id.duplicated().any():
        duplicados = limpia.loc[limpia.image_id.duplicated(False), "image_id"].tolist()
        raise ValueError(f"image_id duplicado: {duplicados}")
    return limpia


def _phash(imagen: Image.Image, bits: int = 8) -> str:
    gris = imagen.convert("L").resize((32, 32), Image.Resampling.LANCZOS)
    bloque = np.asarray(gris, dtype=np.float32)
    transformada = dctn(bloque, type=2, norm="ortho")[:bits, :bits]
    valores = transformada.flatten()[1:]
    umbral = np.median(valores)
    numero = 0
    for valor in valores:
        numero = (numero << 1) | int(valor > umbral)
    return f"{numero:0{(bits * bits - 1 + 3) // 4}x}"


def inspeccionar_imagen(
    ruta: Path, *, max_bytes: int = 20 * 1024 * 1024, max_pixels: int = 40_000_000
) -> dict:
    """Verifica extensión, peso, decodificación, dimensiones y hashes sin editar."""
    ruta = Path(ruta)
    resultado = {
        "file_path": str(ruta),
        "valida": False,
        "bytes": None,
        "formato": None,
        "ancho": None,
        "alto": None,
        "sha256": None,
        "phash": None,
        "error": None,
    }
    if ruta.suffix.lower() not in FORMATOS:
        resultado["error"] = "extension_no_permitida"
        return resultado
    if not ruta.is_file():
        resultado["error"] = "archivo_ausente"
        return resultado
    tamano = ruta.stat().st_size
    resultado["bytes"] = tamano
    if tamano <= 0 or tamano > max_bytes:
        resultado["error"] = "archivo_vacio_o_demasiado_grande"
        return resultado
    try:
        digest = hashlib.sha256()
        with ruta.open("rb") as stream:
            for bloque in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(bloque)
        resultado["sha256"] = digest.hexdigest()
        with Image.open(ruta) as imagen:
            imagen.verify()
        with Image.open(ruta) as imagen:
            ancho, alto = imagen.size
            resultado.update(formato=imagen.format, ancho=ancho, alto=alto)
            if ancho * alto > max_pixels:
                resultado["error"] = "demasiados_pixeles"
                return resultado
            resultado["phash"] = _phash(imagen)
        resultado["valida"] = True
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        resultado["error"] = f"imagen_corrupta:{type(exc).__name__}"
    return resultado


def auditar_dataset(metadata: pd.DataFrame, raiz: Path) -> pd.DataFrame:
    """Audita todas las filas, agrega política de autorización y hashes."""
    resultados = []
    for fila in metadata.to_dict("records"):
        fila_modelo = MetadataImagen.model_validate(fila)
        inspeccion = inspeccionar_imagen(Path(raiz) / fila_modelo.file_path)
        resultados.append(
            {
                "image_id": fila_modelo.image_id,
                **inspeccion,
                "autorizada_para_modelado": fila_modelo.autorizada_para_modelado,
                "split_label": fila_modelo.species_label,
                "specimen_id": fila_modelo.specimen_id,
                "session_id": fila_modelo.session_id,
                "duplicate_of": fila_modelo.duplicate_of,
            }
        )
    columnas = [
        "image_id",
        "file_path",
        "valida",
        "bytes",
        "formato",
        "ancho",
        "alto",
        "sha256",
        "phash",
        "error",
        "autorizada_para_modelado",
        "split_label",
        "specimen_id",
        "session_id",
        "duplicate_of",
    ]
    return pd.DataFrame(resultados, columns=columnas)


def _distancia_hash(a: str, b: str) -> int:
    return (int(a, 16) ^ int(b, 16)).bit_count()


def candidatos_duplicados(
    auditoria: pd.DataFrame, distancia_maxima: int = 4
) -> pd.DataFrame:
    """Devuelve pares exactos o perceptualmente cercanos para revisión manual."""
    columnas = [
        "image_id_a",
        "image_id_b",
        "sha256_igual",
        "distancia_phash",
        "revision_manual_requerida",
        "mismo_specimen",
        "mismo_session",
    ]
    if auditoria.empty:
        return pd.DataFrame(columns=columnas)
    validas = auditoria.loc[auditoria.valida].reset_index(drop=True)
    pares = []
    for i in range(len(validas)):
        for j in range(i + 1, len(validas)):
            a, b = validas.iloc[i], validas.iloc[j]
            exacto = a.sha256 == b.sha256
            distancia = _distancia_hash(a.phash, b.phash)
            if exacto or distancia <= distancia_maxima:
                pares.append(
                    {
                        "image_id_a": a.image_id,
                        "image_id_b": b.image_id,
                        "sha256_igual": exacto,
                        "distancia_phash": distancia,
                        "revision_manual_requerida": True,
                        "mismo_specimen": a.specimen_id == b.specimen_id,
                        "mismo_session": a.session_id == b.session_id,
                    }
                )
    return pd.DataFrame(
        pares,
        columns=columnas,
    )


def _componentes_grupo(
    tabla: pd.DataFrame, duplicate_pairs: pd.DataFrame | None = None
) -> pd.Series:
    """Une ejemplares, sesiones y pares visuales para impedir fugas indirectas."""
    padres = list(range(len(tabla)))

    def encontrar(x):
        while padres[x] != x:
            padres[x] = padres[padres[x]]
            x = padres[x]
        return x

    def unir(a, b):
        ra, rb = encontrar(a), encontrar(b)
        if ra != rb:
            padres[rb] = ra

    propietario: dict[tuple[str, str], int] = {}
    for indice, fila in enumerate(tabla.itertuples(index=False)):
        for tipo, valor in (("sp", fila.specimen_id), ("se", fila.session_id)):
            clave = (tipo, str(valor))
            if not valor or str(valor).strip().lower() in {"nan", "none"}:
                raise ValueError(f"Falta {tipo} para la imagen {fila.image_id}.")
            if clave in propietario:
                unir(indice, propietario[clave])
            else:
                propietario[clave] = indice
    if duplicate_pairs is not None and not duplicate_pairs.empty:
        requeridas = {"image_id_a", "image_id_b"}
        if faltan := requeridas - set(duplicate_pairs.columns):
            raise ValueError(
                f"Faltan columnas para agrupar duplicados: {sorted(faltan)}"
            )
        posiciones = {
            str(image_id): indice
            for indice, image_id in enumerate(tabla["image_id"])
        }
        for par in duplicate_pairs.itertuples(index=False):
            primero = posiciones.get(str(par.image_id_a))
            segundo = posiciones.get(str(par.image_id_b))
            if primero is not None and segundo is not None:
                unir(primero, segundo)
    raices = [encontrar(i) for i in range(len(tabla))]
    codigos = {raiz: f"G{n:05d}" for n, raiz in enumerate(sorted(set(raices)), start=1)}
    return pd.Series([codigos[r] for r in raices], index=tabla.index)


def _validar_etiquetas_duplicados(
    tabla: pd.DataFrame,
    duplicate_pairs: pd.DataFrame | None,
    columna_label: str,
) -> None:
    if duplicate_pairs is None or duplicate_pairs.empty:
        return
    requeridas = {"image_id_a", "image_id_b"}
    if faltan := requeridas - set(duplicate_pairs.columns):
        raise ValueError(f"Faltan columnas para validar duplicados: {sorted(faltan)}")
    etiquetas = tabla.set_index("image_id")[columna_label].to_dict()
    conflictos = []
    for par in duplicate_pairs.itertuples(index=False):
        etiqueta_a = etiquetas.get(str(par.image_id_a))
        etiqueta_b = etiquetas.get(str(par.image_id_b))
        if etiqueta_a is not None and etiqueta_b is not None and etiqueta_a != etiqueta_b:
            conflictos.append((str(par.image_id_a), str(par.image_id_b)))
    if conflictos:
        raise ValueError(
            "Hay candidatos duplicados con etiquetas de especie en conflicto; "
            f"resolver antes del split: {conflictos}"
        )


def crear_split_grupal(
    metadata: pd.DataFrame,
    *,
    semilla: int = 42,
    columna_label: str = "species_label",
    duplicate_pairs: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Crea train/validation/test agrupados por ejemplar y sesión.

    Requiere suficientes componentes independientes para estratificar. No fusiona
    etiquetas ni separa aleatoriamente imágenes correlacionadas.
    """
    if metadata.empty:
        raise ValueError("No hay imágenes para dividir.")
    requeridas = {"image_id", "specimen_id", "session_id", columna_label}
    if faltan := requeridas - set(metadata.columns):
        raise ValueError(f"Faltan columnas para split: {sorted(faltan)}")
    tabla = metadata.copy().reset_index(drop=True)
    _validar_etiquetas_duplicados(tabla, duplicate_pairs, columna_label)
    tabla["group_id"] = _componentes_grupo(tabla, duplicate_pairs)
    if tabla[columna_label].nunique() < 2:
        raise ValueError("Se requieren al menos dos clases para split estratificado.")
    grupos_clase = tabla.groupby(columna_label).group_id.nunique()
    min_grupos = int(grupos_clase.min())
    if min_grupos < 3:
        raise ValueError(
            "No hay tres grupos independientes por clase para crear train/validation/test: "
            + grupos_clase.to_dict().__str__()
        )

    primera = StratifiedGroupKFold(
        n_splits=min(5, min_grupos), shuffle=True, random_state=semilla
    )
    indices = np.arange(len(tabla))
    train_val_idx, test_idx = next(
        primera.split(indices, tabla[columna_label], tabla.group_id)
    )
    train_val = tabla.iloc[train_val_idx]
    grupos_restantes = train_val.groupby(columna_label).group_id.nunique()
    if int(grupos_restantes.min()) < 2:
        raise ValueError("Quedan muy pocos grupos por clase para separar validación.")
    segunda = StratifiedGroupKFold(
        n_splits=min(4, int(grupos_restantes.min())),
        shuffle=True,
        random_state=semilla + 1,
    )
    posiciones = np.arange(len(train_val))
    train_idx, val_idx = next(
        segunda.split(posiciones, train_val[columna_label], train_val.group_id)
    )
    asignacion = pd.Series(index=tabla.index, dtype="object")
    asignacion.iloc[test_idx] = "test"
    asignacion.iloc[train_val.index[val_idx]] = "validation"
    asignacion.iloc[train_val.index[train_idx]] = "train"
    tabla["split"] = asignacion
    salida = tabla[
        ["image_id", "split", columna_label, "group_id", "specimen_id", "session_id"]
    ]
    validar_no_fuga(salida)
    return salida.sort_values(["split", columna_label, "image_id"]).reset_index(
        drop=True
    )


def validar_no_fuga(split: pd.DataFrame) -> None:
    """Falla si un ejemplar, sesión o grupo cruza train, validation o test."""
    for columna in ("group_id", "specimen_id", "session_id"):
        if columna not in split:
            continue
        cruces = split.groupby(columna).split.nunique()
        if cruces.gt(1).any():
            ids = cruces[cruces.gt(1)].index.astype(str).tolist()
            raise ValueError(f"Fuga de {columna} entre particiones: {ids}")


def acuerdo_anotadores(
    anotaciones: pd.DataFrame,
    *,
    anotador_col: str = "annotator_id",
    imagen_col: str = "image_id",
    etiqueta_col: str = "species_label",
) -> dict:
    """Cohen's Kappa sobre imágenes con exactamente dos etiquetas distintas por anotador."""
    requeridas = {anotador_col, imagen_col, etiqueta_col}
    if faltan := requeridas - set(anotaciones.columns):
        raise ValueError(f"Faltan columnas de anotación: {sorted(faltan)}")
    duplicadas = anotaciones.duplicated([imagen_col, anotador_col], keep=False)
    if duplicadas.any():
        raise ValueError("Hay más de una etiqueta por imagen y anotador.")
    conteo = anotaciones.groupby(imagen_col)[anotador_col].nunique()
    ids = conteo[conteo == 2].index
    pares = (
        anotaciones[anotaciones[imagen_col].isin(ids)]
        .pivot(index=imagen_col, columns=anotador_col, values=etiqueta_col)
        .dropna()
    )
    if len(pares) == 0:
        raise ValueError(
            "No hay imágenes anotadas por dos personas para calcular Kappa."
        )
    return {
        "n_imagenes": len(pares),
        "anotadores": [str(x) for x in pares.columns],
        "cohen_kappa": float(cohen_kappa_score(pares.iloc[:, 0], pares.iloc[:, 1])),
        "metodo": "Cohen kappa sin ponderación; pares completos de dos anotadores",
    }
