"""Exportación local de mapa de puertos a PNG, sin teselas ni servicios externos."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import geopandas as gpd
from matplotlib.figure import Figure


def mapa_puertos_png(puntos: gpd.GeoDataFrame, limites: Path | None = None) -> bytes:
    """Renderiza marcadores y límite departamental en PNG listo para descarga."""
    if puntos.empty:
        raise ValueError("No hay puntos con coordenadas para exportar.")
    figura = Figure(figsize=(8, 6), constrained_layout=True)
    eje = figura.subplots()
    if limites and Path(limites).is_file():
        borde = gpd.read_file(limites).to_crs(puntos.crs)
        borde.plot(ax=eje, facecolor="#eaf1f3", edgecolor="#607d86", linewidth=0.8)
    maximo = float(puntos.TMB.max()) if puntos.TMB.notna().any() else 1.0
    puntos.plot(
        ax=eje,
        color="#027d78",
        edgecolor="#092537",
        markersize=(puntos.TMB.fillna(0) / max(maximo, 1.0) * 260 + 18),
    )
    for fila in puntos.itertuples():
        eje.annotate(
            fila.puerto.removeprefix("DPA "),
            (fila.geometry.x, fila.geometry.y),
            xytext=(5, 4),
            textcoords="offset points",
            fontsize=7,
        )
    eje.set(
        title="Puntos de desembarque · Piura",
        xlabel="Longitud (°)",
        ylabel="Latitud (°)",
    )
    eje.set_aspect("equal", adjustable="datalim")
    salida = BytesIO()
    figura.savefig(salida, format="png", dpi=200)
    return salida.getvalue()
