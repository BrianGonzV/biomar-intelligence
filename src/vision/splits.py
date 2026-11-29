"""Particiones reproducibles de visión agrupadas por ejemplar y sesión."""

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from math import isclose
from random import Random
from typing import Literal

from pydantic import BaseModel, Field

from src.vision.metadatos import cargar_catalogo

SPLITS = ("entrenamiento", "validacion", "prueba")
PROPORCIONES_PREDETERMINADAS = {
    "entrenamiento": 0.70,
    "validacion": 0.15,
    "prueba": 0.15,
}


class RegistroParaSplit(BaseModel):
    """Campos mínimos para impedir fuga entre ejemplares y sesiones."""

    imagen_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$")
    ejemplar_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$")
    sesion_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$")
    especie_propuesta: str = Field(pattern=r"^[a-z][a-z0-9_]{1,63}$")


class RegistroConSplit(RegistroParaSplit):
    split: Literal["entrenamiento", "validacion", "prueba"]


class _UnionFind:
    def __init__(self) -> None:
        self.padre: dict[str, str] = {}

    def buscar(self, nodo: str) -> str:
        if nodo not in self.padre:
            self.padre[nodo] = nodo
        if self.padre[nodo] != nodo:
            self.padre[nodo] = self.buscar(self.padre[nodo])
        return self.padre[nodo]

    def unir(self, primero: str, segundo: str) -> None:
        raiz_primero = self.buscar(primero)
        raiz_segundo = self.buscar(segundo)
        if raiz_primero != raiz_segundo:
            self.padre[raiz_segundo] = raiz_primero


def _validar_registros(registros: Iterable[dict]) -> list[RegistroParaSplit]:
    salida = [RegistroParaSplit.model_validate(registro) for registro in registros]
    if not salida:
        raise ValueError("Se requiere al menos un registro para crear particiones.")
    imagenes = [registro.imagen_id for registro in salida]
    if len(imagenes) != len(set(imagenes)):
        raise ValueError("imagen_id no puede repetirse en las particiones.")
    desconocidas = {registro.especie_propuesta for registro in salida} - cargar_catalogo()
    if desconocidas:
        raise ValueError(
            "especie_propuesta fuera del catálogo: " + ", ".join(sorted(desconocidas))
        )
    return salida


def _componentes(registros: list[RegistroParaSplit]) -> list[list[RegistroParaSplit]]:
    union = _UnionFind()
    for registro in registros:
        union.unir(f"ejemplar:{registro.ejemplar_id}", f"sesion:{registro.sesion_id}")

    por_componente: dict[str, list[RegistroParaSplit]] = defaultdict(list)
    for registro in registros:
        raiz = union.buscar(f"ejemplar:{registro.ejemplar_id}")
        por_componente[raiz].append(registro)
    return sorted(
        por_componente.values(), key=lambda grupo: min(f.imagen_id for f in grupo)
    )


def _validar_proporciones(proporciones: Mapping[str, float]) -> dict[str, float]:
    if set(proporciones) != set(SPLITS):
        raise ValueError("proporciones debe declarar entrenamiento, validacion y prueba.")
    normalizadas = {nombre: float(proporciones[nombre]) for nombre in SPLITS}
    if any(valor <= 0 for valor in normalizadas.values()) or not isclose(
        sum(normalizadas.values()), 1.0, abs_tol=1e-9
    ):
        raise ValueError("Las proporciones deben ser positivas y sumar 1.")
    return normalizadas


def _puntaje_asignacion(
    candidato: str,
    grupo: list[RegistroParaSplit],
    conteos: Mapping[str, int],
    conteos_especie: Mapping[str, Counter],
    objetivos: Mapping[str, float],
    objetivos_especie: Mapping[str, Mapping[str, float]],
) -> float:
    tamanio = len(grupo)
    error_total = sum(
        (
            conteos[split] + (tamanio if split == candidato else 0) - objetivos[split]
        )
        ** 2
        / objetivos[split]
        for split in SPLITS
    )
    especies_grupo = Counter(registro.especie_propuesta for registro in grupo)
    error_especies = sum(
        (
            conteos_especie[split][especie]
            + (especies_grupo[especie] if split == candidato else 0)
            - objetivos_especie[especie][split]
        )
        ** 2
        / max(objetivos_especie[especie][split], 1.0)
        for especie in objetivos_especie
        for split in SPLITS
    )
    return error_total + 0.5 * error_especies


def asignar_splits_agrupados(
    registros: Iterable[dict],
    *,
    proporciones: Mapping[str, float] | None = None,
    semilla: int = 42,
) -> list[dict]:
    """Asigna cada componente ejemplar-sesión a un único split reproducible."""
    validados = _validar_registros(registros)
    proporciones = _validar_proporciones(
        proporciones or PROPORCIONES_PREDETERMINADAS
    )
    componentes = _componentes(validados)
    if len(componentes) < len(SPLITS):
        raise ValueError("Se requieren al menos tres componentes independientes.")

    aleatorio = Random(semilla)
    aleatorio.shuffle(componentes)
    componentes.sort(key=len, reverse=True)
    total = len(validados)
    conteos_por_especie = Counter(
        registro.especie_propuesta for registro in validados
    )
    objetivos = {split: total * proporcion for split, proporcion in proporciones.items()}
    objetivos_especie = {
        especie: {
            split: cantidad * proporcion
            for split, proporcion in proporciones.items()
        }
        for especie, cantidad in conteos_por_especie.items()
    }
    conteos = Counter({split: 0 for split in SPLITS})
    conteos_especie = {split: Counter() for split in SPLITS}
    componentes_por_split = Counter({split: 0 for split in SPLITS})
    asignacion: dict[str, str] = {}

    for posicion, grupo in enumerate(componentes):
        restantes = len(componentes) - posicion
        vacios = [split for split in SPLITS if componentes_por_split[split] == 0]
        candidatos = vacios if restantes <= len(vacios) else SPLITS
        elegido = min(
            candidatos,
            key=lambda split: _puntaje_asignacion(
                split,
                grupo,
                conteos,
                conteos_especie,
                objetivos,
                objetivos_especie,
            ),
        )
        componentes_por_split[elegido] += 1
        conteos[elegido] += len(grupo)
        conteos_especie[elegido].update(
            registro.especie_propuesta for registro in grupo
        )
        asignacion.update({registro.imagen_id: elegido for registro in grupo})

    salida = [
        registro.model_dump() | {"split": asignacion[registro.imagen_id]}
        for registro in validados
    ]
    validar_sin_fuga(salida)
    return salida


def validar_sin_fuga(registros: Iterable[dict]) -> dict:
    """Comprueba que ningún componente de ejemplar-sesión cruce un split."""
    validados = [RegistroConSplit.model_validate(registro) for registro in registros]
    base = _validar_registros([registro.model_dump() for registro in validados])
    splits_por_imagen = {registro.imagen_id: registro.split for registro in validados}
    componentes = _componentes(base)
    for componente in componentes:
        splits = {splits_por_imagen[registro.imagen_id] for registro in componente}
        if len(splits) != 1:
            raise ValueError("Un componente de ejemplar y sesión cruza más de un split.")

    por_split = Counter(registro.split for registro in validados)
    if set(por_split) != set(SPLITS):
        raise ValueError("Cada split debe contener al menos un componente independiente.")
    clases_por_split = {
        split: dict(
            sorted(
                Counter(
                    registro.especie_propuesta
                    for registro in validados
                    if registro.split == split
                ).items()
            )
        )
        for split in SPLITS
    }
    return {
        "filas": len(validados),
        "componentes": len(componentes),
        "por_split": dict(sorted(por_split.items())),
        "clases_por_split": clases_por_split,
    }
