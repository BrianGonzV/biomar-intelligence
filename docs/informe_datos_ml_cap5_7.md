# Informe de datos y ML · capítulos V, VI y VII

## V. Implementación (E3-P1-09)

El proceso valida y agrega el registro mensual de DIREPRO Piura en Parquet.
El piloto usa pota, concha de abanico y merluza. El predictor usa rezagos, estacionalidad
y NOAA Niño 1+2. Cada estimador ajusta su propio preprocesamiento con el conjunto de
entrenamiento de su ventana. Optuna evaluó 16 combinaciones por candidato con semilla 42.
Una validación posterior eligió RF entre RF y GBR. Se compararon ambos con el baseline
estacional sobre el mismo test de 36 observaciones.

La app Streamlit comparte puerto, especie y periodo entre observaciones, mapa, consulta
de pronóstico y Escenario 2. El flujo LangGraph ejecuta pronóstico, monitoreo histórico y
recuperación documental en un índice local de fichas oficiales. El escenario usa una
síntesis determinista y señala la revisión humana cuando el ancho de la banda 90 %
alcanza la estimación. Las fuentes recuperadas se limitan a entradas anteriores al mes objetivo.

## VI. Resultados y errores (E3-P1-09 y E4-P1-01)

El [JSON de evaluación](../eval/ml/resultados.json) permite reproducir la tabla de la
[model card](model_card_ml.md). RF redujo el MAE puntual 4,73 % frente al baseline en
test, aunque el intervalo de la diferencia también admite un empeoramiento. GBR quedó
a 0,26 TMB de RF en MAE de test. La cobertura empírica de las bandas 80 % y 90 % fue
69,44 % y 77,78 %. Ambas cubrieron menos observaciones de lo esperado.

Los [residuos ordenados](../eval/errores_test.csv) muestran que RF subestimó el mayor
desembarque observado de pota en abril 2026 en 22.681 TMB. Octubre y septiembre de
2025 y julio de 2026 también figuran entre los cinco mayores errores absolutos.
Los cinco corresponden a pota y quedaron fuera de ambas bandas. Estos son episodios
observados y el estudio carece de evidencia para atribuirles una causa. El error
por puerto queda fuera de alcance porque la unidad modelada es especie × mes × Piura.

| Especie | MAE RF (TMB) | MAE baseline (TMB) |
|---|---:|---:|
| Pota | 9.589,84 | 9.912,14 |
| Concha de abanico | 1.288,36 | 1.657,92 |
| Merluza | 216,80 | 76,22 |

![Evaluación de test y residuos](figuras/evaluacion_final.png)

## VII. Conclusiones de los objetivos 1 y 2 (E4-P1-04)

**Objetivo 1.** El corte de DIREPRO proporcionó 55 meses para cada una de tres especies
regionales seleccionadas. El protocolo conservó huecos y trazabilidad de la fuente
y acotó el pronóstico a Piura ante la menor continuidad de muchas series por puerto.
El mapa distingue las coordenadas referenciales y conserva sin ubicación los puntos anónimos.

**Objetivo 2.** El experimento dejó un baseline, dos candidatos reproducibles y una
medición reservada que revela dónde fallan. El cambio puntual favoreció a RF, pero
la incertidumbre de la diferencia y la cobertura baja impiden recomendar el modelo
para uso operativo. El baseline sigue siendo una referencia de comparación.
