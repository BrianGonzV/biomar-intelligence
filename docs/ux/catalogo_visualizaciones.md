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

## Visión artificial y ampliaciones cartográficas (Integrante 2)

| Visualización | Pregunta que responde | Variables | Estado |
|---|---|---|---|
| Vista previa y ficha de identificación | ¿Qué clase y top-k propone el modelo para esta foto? | especie, confianza calibrada, estado y advertencias | Pendiente de modelo y panel CV |
| Superposición Grad-CAM con opacidad | ¿Qué regiones influyeron en el score del modelo? | imagen, heatmap y clase objetivo | Pendiente de checkpoint; no es explicación taxonómica |
| Galería filtrable de errores | ¿Qué confusiones aparecen por ángulo o luz? | verdad adjudicada, predicción, confianza, ángulo e iluminación | Pendiente de test visual autorizado |
| Matriz de confusión, fiabilidad y cobertura-riesgo | ¿Cómo se distribuyen errores y rechazos? | etiquetas, probabilidades calibradas y umbral | Funciones de cálculo en preparación; panel requiere resultados reales |
| Comparación temporal de puertos | ¿Cómo cambian los volúmenes mensuales de dos puertos? | mes, puerto y TMB | Extensión del mapa existente |
| Mapa local de volumen/serie | ¿Qué puntos tienen datos y cómo varía su volumen? | coordenadas con fuente, periodo, especie y TMB | Marcadores existentes; animación y vista 3D en desarrollo |
| Coropleta | ¿Qué diferencia regional muestra la variable elegida? | total regional asociado a polígonos oficiales | Solo Piura tiene polígono en la capa actual; no permite comparar puertos como áreas |

Todas las visualizaciones futuras deben conservar filtros, unidad, fecha de corte y procedencia; no asignar valor de desembarque a polígonos de puerto inexistentes.
