# Nota para el ensayo de sustentación (E4-P1-11)

## Pregunta 3 · Baseline, mejora y fuga de datos

El baseline calcula el promedio del mismo mes y especie con los 37 meses de
entrenamiento regional. MAE expresa el error típico en TMB y RMSE da más peso
a errores grandes. RF redujo el MAE puntual de 3.882 a 3.698 TMB en test,
pero el IC 95 % del cambio va de −566 a +250 TMB. El comparador estacional
tuvo menor MAE de validación. Mostraremos el split, las ventanas con un mes
de separación, las pruebas de no fuga y el JSON de predicciones.

## Pregunta 7 · Elección de RF y GBR

Hay 111 filas de entrenamiento distribuidas en 37 meses. Se compararon árboles
con un baseline reproducible porque capturan relaciones no lineales y admiten
explicación por permutación y SHAP con pocos predictores tabulares. El estudio
de Yáñez et al. ajustó redes neuronales con 33 años de datos y esfuerzo de
pesca. Aquí el historial es más corto y no incluye esfuerzo. Los resultados
indican errores grandes en meses extremos y desaconsejan conclusiones sobre
superioridad general de una familia de modelos.
[Estudio Yáñez et al.](https://doi.org/10.3856/vol45-issue4-fulltext-4)

La sesión oral y su registro de observaciones quedan bajo responsabilidad del equipo.
