"""Mapa v2: puertos con coordenadas verificadas y cobertura del volumen (E2-P2-12).

Son funciones puras sobre el agregado mensual y la capa geo del Integrante 1.
No usan Streamlit ni mapas base de terceros: el contorno sale de un GeoJSON local,
así que la figura se dibuja sin conexión a internet.
"""

import json
from math import isfinite

import geopandas as gpd
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import pydeck as pdk
from pydantic import BaseModel

from src.data.monitoreo import Filtros, filtrar

COLOR_PUERTO = "#0b7285"
COLOR_BORDE = "#073b4c"
COLOR_SELECCION = "#d9480f"
COLOR_LIMITE = "#748d96"
RELLENO_LIMITE = "rgba(130, 164, 176, .16)"
DIAMETRO_MAXIMO = 48  # píxeles del círculo del puerto con mayor volumen
MARGEN_GRADOS = 0.12  # holgura alrededor de los puertos al enfocar


class CoberturaMapa(BaseModel):
    """Qué parte del volumen filtrado se puede ubicar en el mapa."""

    toneladas_total: float | None
    toneladas_ubicadas: float | None
    toneladas_sin_ubicacion: float | None
    porcentaje_ubicado: float | None
    puertos_ubicados: int
    puertos_sin_ubicacion: list[str]


def volumen_por_puerto(datos: pd.DataFrame, filtros: Filtros) -> pd.Series:
    """TMB por puerto con los filtros de especie y periodo.

    El filtro de puerto no se aplica: el mapa muestra todos los puertos y lo usa
    solo para resaltar uno. Los puertos sin filas en el filtro no aparecen.
    """
    seleccion = filtrar(datos, filtros.model_copy(update={"puerto": None}))
    return seleccion.groupby("puerto").toneladas.sum(min_count=1)


def tabla_puertos(volumen: pd.Series, geografia: gpd.GeoDataFrame) -> pd.DataFrame:
    """Un renglón por puerto con volumen, porcentaje y si tiene coordenadas.

    Reúne los puertos con coordenadas y los que traen datos en el filtro.
    Un puerto con datos que falta en la capa geo cuenta como sin ubicación.
    """
    if not isinstance(volumen, pd.Series):
        raise TypeError("volumen debe ser una Serie indexada por puerto.")
    if not isinstance(geografia, gpd.GeoDataFrame):
        raise TypeError("geografia debe ser un GeoDataFrame.")
    if "puerto" not in geografia:
        raise ValueError("geografia debe incluir la columna 'puerto'.")
    if volumen.index.has_duplicates:
        raise ValueError("volumen no puede tener puertos duplicados.")
    if geografia.puerto.isna().any() or geografia.puerto.duplicated().any():
        raise ValueError("geografia debe tener puertos únicos y no nulos.")
    try:
        valores = pd.to_numeric(volumen, errors="raise").astype("float64")
    except (TypeError, ValueError) as error:
        raise ValueError("volumen debe contener toneladas numéricas.") from error
    observados = valores.dropna()
    if (observados < 0).any() or not observados.map(isfinite).all():
        raise ValueError("las toneladas observadas deben ser finitas y no negativas.")
    if valores.index.hasnans:
        raise ValueError("volumen no puede incluir puertos nulos.")

    ubicados = set(geografia.puerto)
    tabla = pd.DataFrame({"puerto": sorted(set(volumen.index) | ubicados)})
    tabla["toneladas"] = tabla.puerto.map(valores).astype("float64")
    tabla["estado_dato"] = tabla.toneladas.map(
        lambda valor: "sin_datos" if pd.isna(valor) else "observado"
    )
    tabla["ubicado"] = tabla.puerto.isin(ubicados)
    total = tabla.toneladas.sum(min_count=1)
    if pd.notna(total) and not isfinite(total):
        raise ValueError("el volumen total debe ser finito.")
    tabla["porcentaje"] = tabla.toneladas / total * 100 if total > 0 else float("nan")
    return tabla.sort_values(
        ["toneladas", "puerto"], ascending=[False, True], na_position="last"
    ).reset_index(drop=True)


def resumen_cobertura(tabla: pd.DataFrame) -> CoberturaMapa:
    """Volumen que el mapa puede ubicar y puertos con datos que no puede dibujar."""
    requeridas = {"puerto", "toneladas", "ubicado"}
    if not requeridas.issubset(tabla.columns):
        raise ValueError(f"tabla debe incluir las columnas {sorted(requeridas)}.")
    if tabla.puerto.isna().any() or tabla.puerto.duplicated().any():
        raise ValueError("tabla debe tener un renglón por puerto.")
    if not pd.api.types.is_bool_dtype(tabla.ubicado) or tabla.ubicado.isna().any():
        raise ValueError("ubicado debe ser booleano.")
    try:
        toneladas = pd.to_numeric(tabla.toneladas, errors="raise").astype("float64")
    except (TypeError, ValueError) as error:
        raise ValueError(
            "toneladas debe contener números o valores ausentes."
        ) from error
    observadas = toneladas.dropna()
    if (observadas < 0).any() or not observadas.map(isfinite).all():
        raise ValueError("las toneladas observadas deben ser finitas y no negativas.")
    con_datos = toneladas.notna()
    if not con_datos.any():
        return CoberturaMapa(
            toneladas_total=None,
            toneladas_ubicadas=None,
            toneladas_sin_ubicacion=None,
            porcentaje_ubicado=None,
            puertos_ubicados=0,
            puertos_sin_ubicacion=[],
        )
    ubicadas_mask = tabla.ubicado & con_datos
    sin_ubicacion_mask = ~tabla.ubicado & con_datos
    ubicadas = float(toneladas[ubicadas_mask].sum())
    sin_ubicacion = float(toneladas[sin_ubicacion_mask].sum())
    total = ubicadas + sin_ubicacion
    if not all(map(isfinite, (ubicadas, sin_ubicacion, total))):
        raise ValueError("las métricas de cobertura deben ser finitas.")
    return CoberturaMapa(
        toneladas_total=total,
        toneladas_ubicadas=ubicadas,
        toneladas_sin_ubicacion=sin_ubicacion,
        porcentaje_ubicado=ubicadas / total * 100 if total > 0 else None,
        puertos_ubicados=int(ubicadas_mask.sum()),
        puertos_sin_ubicacion=tabla.loc[sin_ubicacion_mask, "puerto"].tolist(),
    )


def _meses(filtros: Filtros) -> pd.DatetimeIndex:
    inicio, fin = pd.Timestamp(filtros.inicio), pd.Timestamp(filtros.fin)
    if fin < inicio or fin >= inicio + pd.DateOffset(years=5):
        raise ValueError("El periodo debe estar ordenado y abarcar hasta 60 meses.")
    return pd.date_range(inicio, fin, freq="MS", name="fecha")


def series_mensuales(
    datos: pd.DataFrame, filtros: Filtros, puertos: list[str]
) -> pd.DataFrame:
    """TMB por mes y puerto; los meses sin observaciones permanecen ausentes.

    El filtro de puerto se ignora para permitir la comparación; sí se aplican
    el periodo y la especie. La ausencia de coordenadas no excluye un puerto.
    """
    meses = _meses(filtros)
    if not puertos or any(not isinstance(p, str) or not p.strip() for p in puertos):
        raise ValueError("Indica al menos un puerto no vacío.")
    if len(set(puertos)) != len(puertos):
        raise ValueError("Los puertos deben ser distintos.")
    seleccion = filtrar(datos, filtros.model_copy(update={"puerto": None}))
    seleccion = seleccion.loc[seleccion.puerto.isin(puertos)]
    agrupado = seleccion.groupby(["fecha", "puerto"], observed=True).toneladas.sum(
        min_count=1
    )
    indice = pd.MultiIndex.from_product([meses, puertos], names=["fecha", "puerto"])
    return agrupado.reindex(indice).rename("toneladas").reset_index()


def figura_comparacion(
    datos: pd.DataFrame,
    filtros: Filtros,
    puerto_a: str,
    puerto_b: str,
    *,
    fuente: str = "",
) -> go.Figure:
    """Compara dos series mensuales sin unir los huecos sin dato."""
    serie = series_mensuales(datos, filtros, [puerto_a, puerto_b])
    fig = go.Figure()
    for puerto, color, simbolo in (
        (puerto_a, COLOR_PUERTO, "circle"),
        (puerto_b, COLOR_SELECCION, "diamond"),
    ):
        fila = serie.loc[serie.puerto.eq(puerto)]
        fig.add_scatter(
            x=fila.fecha,
            y=fila.toneladas,
            name=puerto,
            mode="lines+markers",
            line={"color": color},
            marker={"symbol": simbolo},
            connectgaps=False,
            hovertemplate="%{x|%Y-%m}<br>%{y:,.1f} TMB<extra>%{fullData.name}</extra>",
        )
    fig.update_layout(
        title="Desembarques mensuales por puerto",
        xaxis_title="Mes",
        yaxis_title="Toneladas (TMB)",
    )
    if fuente:
        fig.add_annotation(
            text=fuente,
            x=0,
            y=-0.2,
            xref="paper",
            yref="paper",
            xanchor="left",
            showarrow=False,
        )
    return fig


def _contorno(limite: gpd.GeoDataFrame) -> list[go.Scatter]:
    poligonos = limite.geometry.explode(index_parts=False)
    trazas = []
    for poligono in poligonos[poligonos.geom_type.eq("Polygon")]:
        x, y = poligono.exterior.xy
        trazas.append(
            go.Scatter(
                x=list(x),
                y=list(y),
                mode="lines",
                line={"color": COLOR_LIMITE},
                fill="toself",
                fillcolor=RELLENO_LIMITE,
                hoverinfo="skip",
                showlegend=False,
            )
        )
    return trazas


def _marcadores(puertos, nombre, **marcador):
    return go.Scatter(
        x=puertos.longitud,
        y=puertos.latitud,
        text=puertos.puerto,
        customdata=puertos[
            ["provincia", "distrito", "fuente_coordenadas", "toneladas", "puerto"]
        ].to_numpy(),
        name=nombre,
        mode="markers",
        marker=marcador,
    )


def figura_puertos_mensual(
    datos: pd.DataFrame,
    filtros: Filtros,
    geografia: gpd.GeoDataFrame,
    *,
    limite: gpd.GeoDataFrame | None = None,
    fuente: str = "",
) -> go.Figure:
    """Anima los meses con escala de tamaño constante y cobertura por mes.

    Los puertos sin coordenadas participan en el cálculo de cobertura, pero no
    se les asigna ubicación. La figura incluye meses sin observaciones.
    """
    meses = _meses(filtros)
    seleccion = filtrar(datos, filtros.model_copy(update={"puerto": None}))
    agrupado = seleccion.groupby(["fecha", "puerto"], observed=True).toneladas.sum(
        min_count=1
    )
    volumenes = []
    tablas = []
    for mes in meses:
        try:
            volumen = agrupado.xs(mes, level="fecha")
        except KeyError:
            volumen = pd.Series(dtype="float64")
        volumenes.append(volumen)
        tablas.append(tabla_puertos(volumen, geografia))

    maximos = [tabla.loc[tabla.ubicado, "toneladas"].max() for tabla in tablas]
    maximo = max((float(valor) for valor in maximos if pd.notna(valor)), default=0)
    referencia = 2 * maximo / DIAMETRO_MAXIMO**2 if maximo > 0 else 1

    def contenido(volumen, tabla, mes):
        puertos = geografia.assign(toneladas=geografia.puerto.map(volumen))
        positivos = puertos[puertos.toneladas > 0]
        ceros = puertos[puertos.toneladas.eq(0)]
        ausentes = puertos[puertos.toneladas.isna()]
        hover = (
            "<b>%{text}</b><br>%{customdata[1]}, %{customdata[0]}<br>"
            "Coordenadas: %{customdata[2]}<br>"
        )
        trazas = [
            _marcadores(
                positivos,
                "Volumen desembarcado",
                size=positivos.toneladas,
                sizemode="area",
                sizeref=referencia,
                sizemin=5,
                color=COLOR_PUERTO,
                opacity=0.75,
                line={"color": COLOR_BORDE, "width": 1},
            ).update(hovertemplate=hover + "%{customdata[3]:,.1f} TMB<extra></extra>"),
            _marcadores(
                ceros,
                "Cero TMB observadas",
                size=10,
                symbol="circle-open",
                color=COLOR_PUERTO,
                line={"color": COLOR_BORDE, "width": 2},
            ).update(hovertemplate=hover + "0 TMB observadas<extra></extra>"),
            _marcadores(
                ausentes,
                "Sin datos para estos filtros",
                size=10,
                symbol="x",
                color=COLOR_LIMITE,
                line={"color": COLOR_LIMITE, "width": 2},
            ).update(
                hovertemplate=hover + "Sin datos para estos filtros<extra></extra>"
            ),
        ]
        cobertura = resumen_cobertura(tabla)
        porcentaje = (
            "no disponible"
            if cobertura.porcentaje_ubicado is None
            else f"{cobertura.porcentaje_ubicado:.1f} %"
        )
        sin_ubicacion = (
            "sin datos"
            if cobertura.toneladas_sin_ubicacion is None
            else f"{cobertura.toneladas_sin_ubicacion:,.1f} TMB"
        )
        texto = (f"{fuente}<br>" if fuente else "") + (
            f"{mes:%Y-%m} · volumen ubicado: {porcentaje} · "
            f"sin coordenadas: {sin_ubicacion}. Escala constante entre meses."
        )
        anotacion = {
            "text": texto,
            "x": 0,
            "y": -0.23,
            "xref": "paper",
            "yref": "paper",
            "xanchor": "left",
            "showarrow": False,
            "align": "left",
        }
        return trazas, anotacion

    fig = go.Figure()
    if limite is not None:
        fig.add_traces(_contorno(limite))
    indices = list(range(len(fig.data), len(fig.data) + 3))
    inicio, anotacion = contenido(volumenes[0], tablas[0], meses[0])
    fig.add_traces(inicio)
    frames = []
    for mes, volumen, tabla in zip(meses, volumenes, tablas, strict=True):
        trazas, aviso = contenido(volumen, tabla, mes)
        frames.append(
            go.Frame(
                name=mes.strftime("%Y-%m"),
                data=trazas,
                traces=indices,
                layout=go.Layout(annotations=[aviso]),
            )
        )
    fig.frames = frames
    animacion = {
        "frame": {"duration": 500, "redraw": True},
        "mode": "immediate",
        "transition": {"duration": 0},
    }
    fig.update_layout(
        title="Desembarques mensuales por puerto",
        height=640,
        margin={"t": 90, "b": 160},
        annotations=[anotacion],
        xaxis={"title": "Longitud (°)"},
        yaxis={"title": "Latitud (°)", "scaleanchor": "x", "scaleratio": 1},
        sliders=[
            {
                "active": 0,
                "currentvalue": {"prefix": "Mes: "},
                "steps": [
                    {
                        "label": frame.name,
                        "method": "animate",
                        "args": [[frame.name], animacion],
                    }
                    for frame in frames
                ],
            }
        ],
        updatemenus=[
            {
                "type": "buttons",
                "direction": "left",
                "x": 0,
                "y": -0.12,
                "buttons": [
                    {
                        "label": "Reproducir",
                        "method": "animate",
                        "args": [None, animacion],
                    },
                    {
                        "label": "Pausar",
                        "method": "animate",
                        "args": [
                            [None],
                            {
                                "frame": {"duration": 0, "redraw": False},
                                "mode": "immediate",
                            },
                        ],
                    },
                ],
            }
        ],
    )
    if len(geografia):
        fig.update_xaxes(
            range=[
                geografia.longitud.min() - MARGEN_GRADOS,
                geografia.longitud.max() + MARGEN_GRADOS,
            ]
        )
        fig.update_yaxes(
            range=[
                geografia.latitud.min() - MARGEN_GRADOS,
                geografia.latitud.max() + MARGEN_GRADOS,
            ]
        )
    return fig


def figura_puertos(
    geografia: gpd.GeoDataFrame,
    volumen: pd.Series,
    *,
    limite: gpd.GeoDataFrame | None = None,
    seleccionado: str | None = None,
    fuente: str = "",
    titulo: str = "Puertos de desembarque",
    enfocar_puertos: bool = True,
) -> go.Figure:
    """Dibuja siempre todos los puertos con coordenadas.

    El área del círculo es proporcional a las TMB. Un puerto con cero observado
    usa un círculo vacío; uno sin datos para el filtro usa una cruz.
    El puerto seleccionado lleva un aro grueso, no solo un color distinto.
    """
    puertos = geografia.assign(toneladas=geografia.puerto.map(volumen))
    con_volumen = puertos.toneladas > 0
    volumen_cero = puertos.toneladas.eq(0)
    sin_datos = puertos.toneladas.isna()
    fig = go.Figure()
    if limite is not None:
        fig.add_traces(_contorno(limite))
    hover = (
        "<b>%{text}</b><br>%{customdata[1]}, %{customdata[0]}<br>"
        "Coordenadas: %{customdata[2]}<br>"
    )
    leyenda_tamano = "Sin desembarques observados con estos filtros"
    if con_volumen.any():
        mayor = puertos.loc[con_volumen].nlargest(1, "toneladas").iloc[0]
        fig.add_trace(
            _marcadores(
                puertos[con_volumen],
                "Volumen desembarcado",
                size=puertos.loc[con_volumen, "toneladas"],
                sizemode="area",
                sizeref=2 * mayor.toneladas / DIAMETRO_MAXIMO**2,
                sizemin=5,
                color=COLOR_PUERTO,
                opacity=0.75,
                line={"color": COLOR_BORDE, "width": 1},
            ).update(hovertemplate=hover + "%{customdata[3]:,.1f} TMB<extra></extra>")
        )
        leyenda_tamano = (
            f"Área del círculo proporcional a las TMB. "
            f"El mayor: {mayor.puerto}, {mayor.toneladas:,.1f} TMB"
        )
    if volumen_cero.any():
        fig.add_trace(
            _marcadores(
                puertos[volumen_cero],
                "Cero TMB observadas",
                size=10,
                symbol="circle-open",
                color=COLOR_PUERTO,
                line={"color": COLOR_BORDE, "width": 2},
            ).update(hovertemplate=hover + "0 TMB observadas<extra></extra>")
        )
    if sin_datos.any():
        fig.add_trace(
            _marcadores(
                puertos[sin_datos],
                "Sin datos para estos filtros",
                size=10,
                symbol="x",
                color=COLOR_LIMITE,
                line={"color": COLOR_LIMITE, "width": 2},
            ).update(
                hovertemplate=hover + "Sin datos para estos filtros<extra></extra>"
            )
        )
    if seleccionado in set(puertos.puerto):
        elegido = puertos[puertos.puerto.eq(seleccionado)]
        fig.add_scatter(
            x=elegido.longitud,
            y=elegido.latitud,
            name="Puerto seleccionado",
            mode="markers",
            marker={
                "symbol": "circle-open",
                "size": DIAMETRO_MAXIMO + 16,
                "line": {"color": COLOR_SELECCION, "width": 4},
            },
            hoverinfo="skip",
        )
    fig.add_annotation(
        text=f"{fuente}<br>{leyenda_tamano}" if fuente else leyenda_tamano,
        x=0,
        y=-0.14,
        xref="paper",
        yref="paper",
        xanchor="left",
        showarrow=False,
        align="left",
    )
    fig.update_layout(
        title=titulo,
        height=640,
        margin={"t": 90, "b": 120},
        legend={"orientation": "h", "x": 0, "y": 1, "yanchor": "bottom"},
        xaxis={"title": "Longitud (°)"},
        yaxis={"title": "Latitud (°)", "scaleanchor": "x", "scaleratio": 1},
    )
    if enfocar_puertos and len(puertos):
        fig.update_xaxes(
            range=[
                puertos.longitud.min() - MARGEN_GRADOS,
                puertos.longitud.max() + MARGEN_GRADOS,
            ]
        )
        fig.update_yaxes(
            range=[
                puertos.latitud.min() - MARGEN_GRADOS,
                puertos.latitud.max() + MARGEN_GRADOS,
            ]
        )
    return fig


def html_mapa_offline(figura: go.Figure) -> str:
    """Serializa un mapa cartesiano Plotly con biblioteca y datos integrados.

    Conserva los cuadros y controles de animación. La política del documento
    impide conexiones externas; no admite capas que necesiten servicios web.
    La cámara de Plotly permite descargar el estado visible como PNG.
    """
    if not isinstance(figura, go.Figure):
        raise TypeError("figura debe ser una figura Plotly.")
    if any(traza.type != "scatter" for traza in figura.data) or any(
        traza.type != "scatter" for cuadro in figura.frames for traza in cuadro.data
    ):
        raise ValueError("Solo se admiten capas cartesianas de tipo scatter.")
    if figura.layout.images or any(cuadro.layout.images for cuadro in figura.frames):
        raise ValueError("El mapa offline no admite imágenes externas.")
    contenido = pio.to_html(
        figura,
        include_plotlyjs=True,
        full_html=False,
        auto_play=False,
        config={
            "displaylogo": False,
            "modeBarButtonsToRemove": ["sendChartToCloud"],
            "toImageButtonOptions": {"format": "png"},
        },
    )
    return (
        '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        "script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; "
        "font-src data:; connect-src 'none'; worker-src blob:;\">"
        '<title>Mapa de desembarques</title></head><body>'
        f"{contenido}</body></html>"
    )


def figura_mapa_informe(
    datos: pd.DataFrame,
    filtros: Filtros,
    geografia: gpd.GeoDataFrame,
    *,
    limite: gpd.GeoDataFrame | None = None,
    fuente: str,
) -> go.Figure:
    """Prepara el mapa del periodo con fuente y cobertura visibles."""
    _meses(filtros)
    if not fuente.strip():
        raise ValueError("La fuente debe indicarse en el mapa del informe.")
    volumen = volumen_por_puerto(datos, filtros)
    cobertura = resumen_cobertura(tabla_puertos(volumen, geografia))
    porcentaje = (
        "no disponible"
        if cobertura.porcentaje_ubicado is None
        else f"{cobertura.porcentaje_ubicado:.1f} %"
    )
    sin_ubicacion = (
        "sin datos"
        if cobertura.toneladas_sin_ubicacion is None
        else f"{cobertura.toneladas_sin_ubicacion:,.1f} TMB"
    )
    especie = filtros.especie or "Todas las especies"
    titulo = f"Desembarques por puerto · {especie} · {filtros.inicio} a {filtros.fin}"
    aviso = (
        f"{fuente}<br>Volumen ubicado: {porcentaje} · "
        f"Sin coordenadas: {sin_ubicacion}"
    )
    return figura_puertos(geografia, volumen, limite=limite, fuente=aviso, titulo=titulo)


def png_mapa_informe(figura: go.Figure) -> bytes:
    """Genera un PNG de 2400 × 1600 píxeles con Kaleido y un navegador local.

    Acepta figuras estáticas: para otro periodo se debe preparar una figura nueva.
    """
    if not isinstance(figura, go.Figure):
        raise TypeError("figura debe ser una figura Plotly.")
    if figura.frames:
        raise ValueError("Se requiere una figura estática, sin cuadros de animación.")
    return pio.to_image(figura, format="png", width=1200, height=800, scale=2)


def mapa_columnas_3d(
    geografia: gpd.GeoDataFrame,
    volumen: pd.Series,
    *,
    limite: gpd.GeoDataFrame | None = None,
) -> tuple[pdk.Deck, CoberturaMapa, pd.DataFrame]:
    """Construye columnas 3D, cobertura y tabla de puertos sin ubicación.

    Las alturas se expresan en TMB y se escalan visualmente en metros; no
    representan una altura física. Solo se crean columnas para valores positivos.
    """
    tabla = tabla_puertos(volumen, geografia)
    if geografia.empty:
        raise ValueError("Se requiere al menos un puerto con coordenadas.")
    for columna, minimo, maximo in (("latitud", -90, 90), ("longitud", -180, 180)):
        if columna not in geografia:
            raise ValueError(f"Falta la columna {columna}.")
        valores = pd.to_numeric(geografia[columna], errors="coerce")
        if not valores.between(minimo, maximo).all():
            raise ValueError(f"Coordenadas inválidas en {columna}.")
    cobertura = resumen_cobertura(tabla)
    sin_ubicacion = tabla.loc[~tabla.ubicado].copy()
    ubicados = geografia.assign(toneladas=geografia.puerto.map(volumen))
    positivos = ubicados.loc[ubicados.toneladas > 0]
    registros = positivos[
        ["puerto", "longitud", "latitud", "toneladas", "fuente_coordenadas"]
    ].to_dict("records")
    capas = []
    if limite is not None:
        if limite.crs is None:
            raise ValueError("El límite debe declarar su CRS.")
        capas.append(
            pdk.Layer(
                "GeoJsonLayer",
                json.loads(limite.to_crs("EPSG:4326").to_json()),
                id="limite-local",
                filled=True,
                stroked=True,
                get_fill_color=[130, 164, 176, 40],
                get_line_color=[116, 141, 150, 255],
                line_width_min_pixels=1,
                pickable=False,
            )
        )
    capas.append(
        pdk.Layer(
            "ColumnLayer",
            registros,
            id="volumen-puerto",
            get_position="[longitud, latitud]",
            get_elevation="toneladas",
            elevation_scale=1,
            radius=1500,
            disk_resolution=12,
            extruded=True,
            get_fill_color=[11, 114, 133, 190],
            pickable=True,
        )
    )
    mapa = pdk.Deck(
        layers=capas,
        map_style=None,
        initial_view_state=pdk.ViewState(
            latitude=float(geografia.latitud.mean()),
            longitude=float(geografia.longitud.mean()),
            zoom=6.5,
            pitch=45,
        ),
        tooltip={
            "text": "{puerto}\n{toneladas} TMB\nCoordenadas: {fuente_coordenadas}"
        },
        description="Altura visual proporcional a las toneladas; no es altura física.",
    )
    return mapa, cobertura, sin_ubicacion
