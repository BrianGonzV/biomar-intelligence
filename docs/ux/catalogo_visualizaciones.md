# Catálogo de visualizaciones: parte datos (E1-P1-12)

El filtro de puerto, especie y periodo se comparte entre las vistas. El histórico
usa el agregado mensual de DIREPRO, con unidad TMB y fecha de corte visible.

| # | Visualización | Pregunta que responde | Datos | Página |
|---|---------------|-----------------------|-------|--------|
| 1 | Tarjetas KPI (último mes, variación frente al mismo mes del año anterior, mes pico, puerto líder) | ¿Cómo va el desembarque ahora? | agregado mensual | Dashboard de desembarques |
| 2 | Serie histórica con pronóstico, banda de intervalo y baseline | ¿Cómo se ha comportado y qué se espera? | agregado mensual + salida del modelo | Dashboard de desembarques |
| 3 | Mapa de calor año por mes | ¿En qué meses y años se pesca más? | agregado año-mes | Dashboard de desembarques |
| 4 | Ranking de puertos y especies | ¿Qué puertos y especies pesan más? | agregado por puerto y especie | Dashboard de desembarques |
| 5 | Pequeños múltiplos por especie | ¿Cómo cambia cada especie? | serie por especie | Dashboard de desembarques |
| 6 | Descomposición STL | ¿Cuánto es tendencia, estacionalidad y resto? | serie mensual | Dashboard de desembarques |
| 7 | Boxplot estacional | ¿Qué tan variable es cada mes? | serie mensual | Dashboard de desembarques |
| 8 | Indicador de volumen proyectado frente al histórico | ¿Este pronóstico es alto o bajo comparado con otros años? | histórico + pronóstico | Pronóstico |
| 9 | Cascada o tornado de SHAP local | ¿Por qué el modelo predice esto? | valores SHAP | Pronóstico |
| 10 | Escenario con deslizador de anomalía Niño 1+2 | ¿Cómo responde el modelo al variar la anomalía dentro del rango de entrenamiento? | modelo + anomalía NOAA con rezago de dos meses | Pronóstico |
| 11 | Real frente a predicho, residuos, cobertura de intervalos | ¿Qué tan bueno es el modelo y dónde falla? | resultados en `eval/ml/` | Laboratorio ML |
| 12 | Mapa de calor de error regional por especie y mes | ¿En qué especies y meses se equivoca más? | resultados en `eval/ml/` | Laboratorio ML |
| 13 | Anomalía Niño 1+2 de NOAA junto al desembarque | ¿Qué asociación se observa en entrenamiento? | NOAA + agregado regional | Notebook EDA |
| 14 | Mapa con marcadores de volumen observado | ¿Dónde se ubican los puntos con referencias geográficas? | agregado mensual, puntos DHN/INEI y ANA, límite IGN | Mapa |

## Extensión de Integrante 2: visión y mapas

**Estado: catálogo de diseño, implementación y límites actuales.** Relacionado con E1-P2-12. Cada entrada identifica la pregunta que responde, el artefacto disponible y su límite. El panel Mapa y los paneles de visión están en la navegación de `app.py`; no todas las figuras de este catálogo tienen una interfaz integrada.

### Mapas

| ID | Pregunta que responde | Artefacto o fuente | Estado y límite actual |
|---|---|---|---|
<<<<<<< HEAD
| MAP-01 | ¿Qué puertos tienen volumen geolocalizable en el periodo/especie filtrados y qué parte queda sin coordenadas? | `src/ui/maps.py:figura_puertos`, `tabla_puertos`, `resumen_cobertura`; agregado mensual y geografía local | Implementado como figura y tabla. Distingue cero observado de ausencia; no está integrado en la vista final ni sustituye coordenadas faltantes. |
| MAP-02 | ¿Cómo cambia mensualmente el volumen por puerto y la cobertura geográfica? | `figura_puertos_mensual`, `series_mensuales` | Implementado con cuadros, botones y deslizador. La escala es fija para comparación; faltan controles de la aplicación y prueba offline de la vista completa. |
| MAP-03 | ¿Cómo se comparan dos puertos seleccionados sin ocultar meses ausentes? | `figura_comparacion` | Implementado como series temporales. La elección de puertos debe ser visible y accesible en la interfaz final. |
| MAP-04 | ¿Qué contraste espacial ofrece una columna 3D sin mapa base externo? | `mapa_columnas_3d` y resumen de cobertura | Implementado como especificación pydeck sin tiles. La altura es visual, no física; la capa necesita integración y revisión de legibilidad. |
| MAP-05 | ¿Qué figura estática reproducible puede incorporarse al informe? | `figura_mapa_informe`, `png_mapa_informe` | Implementado y exportado con Kaleido. El PNG debe acompañarse de fuente, periodo, especie y cobertura; no reemplaza la tabla de puertos sin ubicación. |
=======
| MAP-01 | ¿Qué puertos tienen volumen geolocalizable en el periodo/especie filtrados y qué parte queda sin coordenadas? | `src/ui/maps.py:figura_puertos`, `tabla_puertos`, `resumen_cobertura`; agregado mensual y geografía local | Integrado en el panel Mapa con filtros compartidos, marcadores y tabla/cobertura. La selección de un puerto sincroniza el filtro; no imputa coordenadas ausentes. |
| MAP-02 | ¿Cómo cambia mensualmente el volumen por puerto y la cobertura geográfica? | `figura_puertos_mensual`, `series_mensuales` | Animación y exportación HTML offline integradas. Prueba local con tres meses; la cobertura espacial depende de los puertos con coordenadas. |
| MAP-03 | ¿Cómo se comparan dos puertos seleccionados sin ocultar meses ausentes? | `figura_comparacion` | Función implementada; no está expuesta como vista independiente del panel Mapa. |
| MAP-04 | ¿Qué contraste espacial ofrece una columna 3D sin mapa base externo? | `mapa_columnas_3d` y resumen de cobertura | Vista 3D integrada, sin tiles externos. La altura es visual, no física; la evidencia probó dos capas, no el requisito completo de tres capas sustantivas. |
| MAP-05 | ¿Qué figura estática reproducible puede incorporarse al informe? | `figura_mapa_informe`, `png_mapa_informe` | Exportación implementada con Kaleido. El PNG debe acompañarse de fuente, periodo, especie y cobertura; no reemplaza la tabla de puertos sin ubicación. |
| MAP-06 | ¿Qué diferencia regional muestra la variable elegida? | Polígonos oficiales y agregado regional | Fuera de alcance mientras solo haya un polígono departamental de Piura; no permite comparar puertos como áreas. |
>>>>>>> c0ace0b (etapa 4)

### Visión artificial

| ID | Pregunta que responde | Artefacto o fuente | Estado y límite actual |
|---|---|---|---|
| VIS-01 | ¿Qué debe informar una identificación: propuesta, rechazo, estado del modelo o necesidad de revisión? | Contrato y criterios en `src/vision/inference.py`, `configs/vision_clases.yaml` | El panel puede proponer clase y confianza o abstenerse con el checkpoint local. Resultado experimental; no es certeza taxonómica ni aprobación operativa. |
| VIS-02 | ¿Qué clases se confunden y qué errores generan mayor riesgo? | `src/vision/metricas.py`: matriz de confusión, Macro-F1, recall y riesgos | Hay evaluación de test real (n=72; macro-F1 0,824), pero catálogo y etiquetas esperan revisión especialista; jurel tiene n=5. |
| VIS-03 | ¿Cómo cambian las métricas por ángulo y luz? | Metadatos de imagen y política de métricas | No disponible: los metadatos de ángulo/iluminación son `unknown`; no se infieren estratos. |
| VIS-04 | ¿Qué ejemplos explican fallos, rechazos o activaciones del modelo? | Grad-CAM y futura galería de errores | Hay un Grad-CAM demostrativo; no hay galería adjudicada de errores/OOD ni se publican imágenes. |
| VIS-05 | ¿Cuánta cobertura se pierde al rechazar casos difíciles y qué riesgo queda? | Resultados de cobertura-riesgo en `eval/vision/resultados.json` | Umbral provisional τ=0,7226: validation 62/72 con riesgo 4,8 %; test 59/72 sin error aceptado. Muestras pequeñas; no implica riesgo cero. |

### Reglas de presentación

1. Toda visualización debe mostrar o enlazar su fuente, periodo, filtros y unidades; una cifra sin contexto no entra al dashboard ni al informe.
2. Mapas deben mostrar cobertura, datos sin coordenadas y el significado de cero/ausencia. No se debe inferir una ubicación para mejorar la apariencia.
3. Las visualizaciones de visión deben declarar versión de catálogo, split y modelo; si faltan, deben mostrar un estado vacío o pendiente, no una métrica ficticia.
4. Color, texto alternativo, tabla equivalente y descarga deben revisarse en la interfaz final. La exportación PNG actual no acredita por sí misma accesibilidad ni calidad de impresión.
5. Las figuras de informe se regeneran desde artefactos versionados. Las capturas manuales no son fuente de cifras.

### Pendientes de integración

- Integrante 2 entrega funciones, contratos y este catálogo; Integrante 4 integra vistas, navegación y AppTest de estados reales/vacíos.
- La coropleta queda fuera de esta v0 hasta contar con polígonos y soporte adecuados.
- La galería adjudicada de errores/OOD y revisión de shortcut learning requieren evaluación especializada; el Grad-CAM existente es ilustrativo.
