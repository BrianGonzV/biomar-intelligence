# Inventario de fuentes tabulares (E1-P1-01)

Consulta del 28/11/2026. El piloto usa desembarques DIREPRO Piura y una anomalía
mensual NOAA. Las demás fuentes aportan contexto o quedan como candidatas.

## Desembarques

| # | Fuente | URL | Qué trae | Periodo | Granularidad | Formato | Licencia | Estado |
|---|--------|-----|----------|---------|--------------|---------|----------|--------|
| 1 | DIREPRO Piura (Gobierno Regional de Piura), volumen mensual por punto de desembarque y especie | [Ficha y licencia](https://www.datosabiertos.gob.pe/dataset/volumen-de-desembarque-mensual-de-recursos-hidrobiol%C3%B3gicos-por-puerto-y-por-especie-en-la), [CSV corte 07-2026](https://www.datosabiertos.gob.pe/dataset/volumen-de-desembarque-mensual-de-recursos-hidrobiol%C3%B3gicos-por-puerto-y-por-especie-en-la-2) | TMB, provincia, distrito, ubigeo y tipo de puerto | ene 2022 a jul 2026 | mensual, `FECHA_CORTE` fin de mes | CSV, 4 703 filas, 15 puntos, 169 especies | Open Data Commons Attribution License (ODC-BY) | Descarga local registrada el 28/11/2026 |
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
| 9 | NOAA/CPC, OISST v2.1 Niño 1+2 | [Índices mensuales](https://www.cpc.ncep.noaa.gov/data/indices/index.shtml), [tabla TXT](https://www.cpc.ncep.noaa.gov/data/indices/sstoi.indices), [actualización](https://cpc.ncep.noaa.gov/data/indices/Readme.index.shtml) | Anomalía mensual en °C, climatología 1991–2020, 0–10°S y 90–80°O | Serie desde 1982. Extracto local nov 2021–jun 2026 para el piloto | Datos públicos NOAA. Se conserva el extracto y la atribución |

## Lo que se ve en la fuente 1 (revisada con el archivo real)
- Solo cubre Piura. No hay datos de La Libertad ni de Áncash.
- Tiene números con coma de miles sin comillas (por ejemplo `3,027.378`) en 169 filas; la ingesta los corrige.
- 50 filas sin especie ni volumen (un punto sin registro ese mes) y 1 fila con especie pero sin volumen; ningún cero. Un mes que no aparece se trata como sin dato, no como cero.
- Los 5 puntos privados (PDP Privado 1 a 5) vienen anónimos.
- Falta confirmar en la ficha qué significa exactamente `FECHA_CORTE` (se asume el mes del volumen).
- Para jurel, caballa, bonito y anchoveta casi no hay datos aquí; si el piloto de visión usa esas especies, hay que buscar otra fuente (fuentes 2 y 3).
