# Inventario de fuentes tabulares (E1-P1-01)

Fecha de la búsqueda: 28/11/2026. Estado: las fuentes de abajo salieron de una búsqueda
en internet; las que dicen "por verificar" todavía hay que abrirlas y revisar a mano
(periodo real, columnas y licencia) antes de usarlas.

## Desembarques

| # | Fuente | URL | Qué trae | Periodo | Granularidad | Formato | Licencia | Estado |
|---|--------|-----|----------|---------|--------------|---------|----------|--------|
| 1 | Gobierno Regional de Piura (Dirección Regional de la Producción), datos abiertos: volumen de desembarque mensual por puerto y por especie, región Piura | https://datosabiertos.gob.pe/dataset/volumen-de-desembarque-mensual-de-recursos-hidrobiol%C3%B3gicos-por-puerto-y-por-especie-en-la | Toneladas métricas brutas (TMB) por especie y punto de desembarque | por verificar (publicado/modificado 04/03/2025) | mensual, puerto y especie | CSV | ODbL (según la ficha) | por verificar: hay una segunda ficha parecida (terminada en `-la-2`), revisar si es otro periodo |
| 2 | PRODUCE, Tablero BI Pesca | https://www.gob.pe/institucion/produce/informes-publicaciones/1942650-tablero-bi-pesca | Desembarque por departamento, puerto o localidad, ámbito, destino, utilización y especie; permite descarga resumida | 2016 a 2020 (según la página) | por verificar si es mensual | por verificar | por verificar | por verificar |
| 3 | PRODUCE, Anuario Estadístico Pesquero y Acuícola (2022 y otros años) | https://www.producempresarial.pe/wp-content/uploads/2024/01/Anuario_Estadistico_Pesquero_y_Acuicola_2022.pdf | Tablas de desembarque por puerto y por especie, algunas con detalle mensual (por ejemplo anchoveta para harina y aceite) | 2013 a 2022 en los cuadros de serie | anual y mensual según el cuadro | PDF (hay que extraer las tablas) | por verificar | por verificar; buscar la versión en el sitio oficial de PRODUCE |
| 4 | INEI, Compendio Estadístico (capítulo Pesca) | https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1758/cap14/cap14.pdf | Desembarque de recursos marítimos según puerto (fuente original PRODUCE) | 2013 a 2019 | anual | PDF | por verificar | sirve de contexto y para contrastar totales, no para modelar mensual |
| 5 | IMARPE, reportes de pesquería artesanal | https://sinia.minam.gob.pe/sites/default/files/archivos/public/docs/Reporte.Pesc_.Artes_.Setiembre.2025.pdf | Reporte mensual por región, con desembarque por localidad (el ejemplo encontrado es de la Región Lima) | por verificar | mensual | PDF | por verificar | falta ver si existen los de La Libertad y Áncash |
| 6 | FAO FishStat | https://www.fao.org/fishery/en/statistics | Capturas por país y especie | — | anual y por país | — | — | sin revisar; no sirve para puerto/mes |

## Variables ambientales

| # | Fuente | URL | Qué trae | Notas | Estado |
|---|--------|-----|----------|-------|--------|
| 7 | NOAA / CPC, Oceanic Niño Index (ONI) | https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/index.php | Índice ONI mensual trimestral (Niño 3.4) | La página dice que desde 2026 el monitoreo oficial usa el RONI (índice relativo), aunque la página del ONI se sigue actualizando. Hay que decidir cuál usamos y anotarlo. | por verificar la descarga |
| 8 | ENFEN (Perú) | enfen.gob.pe | Comunicados oficiales e Índice Costero El Niño | Más cercano a la costa peruana que el ONI | sin revisar |

## Cosas que se notan en la búsqueda
- No encontré un archivo abierto de desembarque mensual por puerto y especie para La Libertad (Salaverry o Malabrigo). Sí hay uno para Piura (fuente 1).
- Para Chimbote y Chicama hay datos anuales (INEI) y las tablas del anuario de PRODUCE.
- Por eso en la reunión del equipo hay que decidir si el piloto se queda en La Libertad/Áncash o incluye puertos de Piura. El plan permite "otros puertos según haya datos".
