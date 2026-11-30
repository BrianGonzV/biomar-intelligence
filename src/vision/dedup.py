"""Controles reproducibles de integridad y similitud para imágenes de visión."""

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from hashlib import sha256
from itertools import combinations
from math import cos, isfinite, pi, sqrt
from pathlib import Path
from statistics import median

from PIL import Image, UnidentifiedImageError

TAMANO_PHASH = 32
COEFICIENTES_PHASH = 8


def _sha256_archivo(ruta: Path) -> str:
    digest = sha256()
    with ruta.open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(1024 * 1024), b""):
            digest.update(bloque)
    return digest.hexdigest()


def _matriz_dct_baja(pixeles: list[int]) -> list[float]:
    """Calcula la región 8×8 de la DCT-II sobre una imagen gris de 32×32."""
    if len(pixeles) != TAMANO_PHASH**2:
        raise ValueError("El pHash requiere una imagen redimensionada a 32×32.")
    cosenos = [
        [cos((2 * posicion + 1) * frecuencia * pi / (2 * TAMANO_PHASH))
         for posicion in range(TAMANO_PHASH)]
        for frecuencia in range(COEFICIENTES_PHASH)
    ]
    coeficientes = []
    for fila in range(COEFICIENTES_PHASH):
        escala_fila = sqrt(1 / TAMANO_PHASH) if fila == 0 else sqrt(2 / TAMANO_PHASH)
        for columna in range(COEFICIENTES_PHASH):
            escala_columna = (
                sqrt(1 / TAMANO_PHASH)
                if columna == 0
                else sqrt(2 / TAMANO_PHASH)
            )
            valor = sum(
                pixeles[y * TAMANO_PHASH + x]
                * cosenos[fila][y]
                * cosenos[columna][x]
                for y in range(TAMANO_PHASH)
                for x in range(TAMANO_PHASH)
            )
            coeficientes.append(valor * escala_fila * escala_columna)
    return coeficientes


def phash_imagen(ruta: Path) -> str:
    """Devuelve un pHash hexadecimal de 64 bits o propaga un error de lectura."""
    with Image.open(ruta) as abierta:
        abierta.verify()
    with Image.open(ruta) as abierta:
        gris = abierta.convert("L").resize(
            (TAMANO_PHASH, TAMANO_PHASH), Image.Resampling.LANCZOS
        )
        pixeles = list(gris.get_flattened_data())
    coeficientes = _matriz_dct_baja(pixeles)
    umbral = median(coeficientes[1:])
    bits = "".join("1" if valor > umbral else "0" for valor in coeficientes)
    return f"{int(bits, 2):016x}"


def distancia_phash(primero: str, segundo: str) -> int:
    """Calcula la distancia de Hamming entre dos pHash de 64 bits."""
    if any(len(valor) != 16 for valor in (primero, segundo)):
        raise ValueError("Cada pHash debe tener exactamente 16 caracteres hexadecimales.")
    try:
        return (int(primero, 16) ^ int(segundo, 16)).bit_count()
    except ValueError as error:
        raise ValueError("Cada pHash debe ser hexadecimal.") from error


def analizar_imagenes(
    rutas: Iterable[Path | str], *, umbral_hamming: int = 8
) -> dict:
    """Reporta corruptas y candidatas, sin borrar ni excluir archivos en disco."""
    if not 0 <= umbral_hamming <= 64:
        raise ValueError("umbral_hamming debe estar entre 0 y 64.")

    validas = []
    corruptas = []
    for ruta_original in rutas:
        ruta = Path(ruta_original)
        try:
            validas.append(
                {
                    "archivo": str(ruta),
                    "sha256": _sha256_archivo(ruta),
                    "phash": phash_imagen(ruta),
                }
            )
        except (FileNotFoundError, OSError, UnidentifiedImageError) as error:
            corruptas.append({"archivo": str(ruta), "error": type(error).__name__})

    validas.sort(key=lambda registro: registro["archivo"])
    corruptas.sort(key=lambda registro: registro["archivo"])
    por_sha256: dict[str, list[str]] = defaultdict(list)
    for registro in validas:
        por_sha256[registro["sha256"]].append(registro["archivo"])
    exactos = [
        {"sha256": huella, "archivos": sorted(archivos)}
        for huella, archivos in sorted(por_sha256.items())
        if len(archivos) > 1
    ]
    representantes = {}
    for registro in validas:
        representantes.setdefault(registro["sha256"], registro)
    perceptuales = []
    for primero, segundo in combinations(
        sorted(representantes.values(), key=lambda registro: registro["archivo"]), 2
    ):
        distancia = distancia_phash(primero["phash"], segundo["phash"])
        if distancia <= umbral_hamming:
            perceptuales.append(
                {
                    "archivo_a": primero["archivo"],
                    "archivo_b": segundo["archivo"],
                    "distancia_hamming": distancia,
                }
            )
    return {
        "validas": validas,
        "corruptas": corruptas,
        "duplicados_exactos": exactos,
        "candidatos_perceptuales": perceptuales,
    }


def candidatos_por_embedding(
    vectores: Mapping[str, Sequence[float]], *, umbral_similitud: float
) -> list[dict]:
    """Compara embeddings precomputados; no carga ni infiere un modelo visual."""
    if not 0 <= umbral_similitud <= 1:
        raise ValueError("umbral_similitud debe estar entre 0 y 1.")
    if not vectores:
        return []
    dimensiones = {len(vector) for vector in vectores.values()}
    if len(dimensiones) != 1 or 0 in dimensiones:
        raise ValueError("Todos los embeddings deben tener la misma dimensión positiva.")

    normalizados = {}
    for imagen_id, vector in vectores.items():
        if not imagen_id:
            raise ValueError("Cada embedding requiere un imagen_id no vacío.")
        if not all(isfinite(valor) for valor in vector):
            raise ValueError("Los embeddings deben contener solo valores finitos.")
        norma = sqrt(sum(valor**2 for valor in vector))
        if norma == 0:
            raise ValueError("Un embedding no puede tener norma cero.")
        normalizados[imagen_id] = [valor / norma for valor in vector]

    candidatos = []
    for imagen_a, imagen_b in combinations(sorted(normalizados), 2):
        similitud = sum(
            valor_a * valor_b
            for valor_a, valor_b in zip(
                normalizados[imagen_a], normalizados[imagen_b], strict=True
            )
        )
        if similitud >= umbral_similitud:
            candidatos.append(
                {
                    "imagen_a": imagen_a,
                    "imagen_b": imagen_b,
                    "similitud_coseno": similitud,
                }
            )
    return candidatos
