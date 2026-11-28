# Catálogo de visualizaciones: parte datos (E1-P1-12)

Cada gráfico responde una pregunta concreta y usa datos reales de `data/aggregates/`.
Todos llevan título, unidades, fuente y fecha, y no dependen solo del color.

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
| 10 | Escenarios "qué pasaría si" con deslizadores ambientales | ¿Cambia mucho el resultado si cambia la temperatura o el ENSO? | modelo + variables | Pronóstico |
| 11 | Real frente a predicho, residuos, cobertura de intervalos | ¿Qué tan bueno es el modelo y dónde falla? | resultados en `eval/ml/` | Laboratorio ML |
| 12 | Mapa de calor de error por especie y puerto | ¿Dónde se equivoca más? | resultados en `eval/ml/` | Laboratorio ML |
| 13 | Serie del ONI o del índice costero junto al desembarque | ¿Se mueve el desembarque con el ambiente? | ONI/ENFEN + agregado | Dashboard / Mapa |
