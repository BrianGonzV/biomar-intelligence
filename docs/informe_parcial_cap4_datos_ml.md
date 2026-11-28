# Informe parcial: sección de datos y diseño experimental tabular (E1-P1-11)

Borrador del Integrante 1 para el capítulo IV. Completar con los resultados de la viabilidad.

## 4.1 Datos
Se trabaja con series mensuales de desembarque (en toneladas) por puerto y por especie.
Las fuentes y su licencia están en el inventario. La fuente principal es el archivo de datos
abiertos de la DIREPRO Piura: de enero de 2022 a julio de 2026 (55 meses), 15 puntos de
desembarque y 169 especies. Los puertos y especies finales dependen de la decisión de alcance
del informe de viabilidad.
Variables adicionales: índice ambiental (ONI u otro índice costero) y calendario de veda.

## 4.2 Hipótesis
- H1: un modelo con datos rezagados, estacionalidad y variables ambientales predice el
  desembarque mensual con menor error que el promedio estacional.
- H2: los modelos de árboles (Random Forest y Gradient Boosting) funcionan mejor que el
  baseline con pocos datos mensuales y se pueden explicar con SHAP.

## 4.3 Diseño experimental
- División temporal: entrenamiento y validación con los meses anteriores; los últimos 6 a
  12 meses quedan como test que no se toca hasta el final. Con solo 55 meses, una propuesta
  inicial es dejar los últimos 12 como test y usar el resto con ventana creciente; hay que
  decidirlo en la Etapa 2.
- Las variables de rezago y medias móviles se calculan solo con información anterior al mes
  que se predice, para evitar fuga de datos.
- Baseline: promedio estacional por especie y puerto con datos de entrenamiento.
- Modelos: Random Forest y Gradient Boosting, con búsqueda de hiperparámetros con Optuna
  usando validación cruzada temporal.
- Semillas fijas y registro de todas las corridas en MLflow.

## 4.4 Métricas
MAE y RMSE en toneladas, error por especie, puerto y mes, y cobertura de los intervalos
de predicción. Detalle en `docs/metricas_aceptacion.md`.

## 4.5 Riesgos
Pocas series con 36 meses continuos, huecos en los datos y eventos extremos como El Niño.
Si pasa, se acota el alcance y se declara.
