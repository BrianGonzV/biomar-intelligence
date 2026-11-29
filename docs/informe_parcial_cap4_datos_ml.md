# Informe parcial: sección de datos y diseño experimental tabular (E1-P1-11)

Diseño experimental del piloto regional de Piura.

## 4.1 Datos
Se trabaja con series mensuales de desembarque (en toneladas) por puerto y por especie.
Las fuentes y su licencia están en el inventario. La fuente principal es el archivo de datos
abiertos de la DIREPRO Piura: de enero de 2022 a julio de 2026 (55 meses), 15 puntos de
desembarque y 169 especies. Se eligió el nivel regional para pota, concha de abanico
y merluza por sus 55 meses consecutivos. El puerto se conserva para la exploración
histórica. Las variables externas se construyen con la anomalía Niño 1+2 de NOAA
y el calendario parcial de vedas.

## 4.2 Hipótesis
- H1: un modelo con datos rezagados, estacionalidad y variables ambientales predice el
  desembarque mensual con menor error que el promedio estacional.
- H2: los modelos de árboles (Random Forest y Gradient Boosting) funcionan mejor que el
  baseline con pocos datos mensuales y se pueden explicar con SHAP.

## 4.3 Diseño experimental
- Se reservan 37 meses de entrenamiento, 6 de validación y 12 de test. Optuna usa
  dentro del entrenamiento tres ventanas expansivas de cuatro meses de validación y
  un mes de separación.
- Las variables de rezago y medias móviles se calculan solo con información anterior al mes
  que se predice, para evitar fuga de datos.
- Baseline estacional por especie a nivel regional con datos de entrenamiento.
- Modelos: Random Forest y Gradient Boosting, con búsqueda de hiperparámetros con Optuna
  usando validación cruzada temporal.
- Semillas fijas y registro de todas las corridas en MLflow.

## 4.4 Métricas
MAE y RMSE en TMB, error por especie y mes, y cobertura de los intervalos
de predicción. Detalle en `docs/metricas_aceptacion.md`.

## 4.5 Riesgos
Pocas series con 36 meses continuos, huecos en los datos y eventos extremos como El Niño.
Si pasa, se acota el alcance y se declara.
