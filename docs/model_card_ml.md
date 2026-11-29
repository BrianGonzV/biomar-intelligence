# Model card · Desembarques mensuales de Piura (E2-P1-10 y E4-P1-07)

**Modelo experimental.** Random Forest, registrado como `biomar-piura` versión 1 en el
registro local de MLflow. El [manifiesto de selección](../eval/ml/seleccion.json) contiene
semilla 42, parámetros, versiones y hashes SHA-256. El [registro](../eval/ml/registro_mlflow.json)
vincula los tres experimentos. El [paquete joblib](../eval/ml/modelo.joblib) reúne el pipeline,
el baseline regional y cuatro regresores por cuantiles para servir las bandas.

## Datos y protocolo

DIREPRO Piura, enero 2022 a julio 2026. Los modelos usan tres especies con 55 observaciones
mensuales cada una. Se utilizaron 111 filas de entrenamiento con imputación dentro del
pipeline, 18 de validación y 36 de test. RF se eligió entre los dos candidatos por menor
MAE de validación. El baseline obtuvo el menor MAE de validación entre los tres.

Los predictores incluyen especie, estacionalidad, desembarques rezagados, medias móviles
y anomalía NOAA Niño 1+2 de dos meses atrás. El calendario de veda parcial no aporta
valores observados durante el entrenamiento. La evaluación supone que el desembarque
del mes anterior está disponible. El archivo de DIREPRO y el índice NOAA son
recopilaciones retrospectivas y la prueba carece de versiones históricas de publicación.

## Evaluación

| Modelo | MAE entrenamiento (TMB) | MAE validación (TMB) | MAE test (TMB) | RMSE test (TMB) |
|---|---:|---:|---:|---:|
| Baseline | 1.208,69 | 1.325,94 | 3.882,09 | 7.506,99 |
| RF | 975,28 | 1.685,93 | 3.698,34 | 6.842,98 |
| GBR | 936,99 | 1.776,35 | 3.698,60 | 6.882,39 |

La diferencia RF − baseline fue −183,76 TMB, con IC 95 % bootstrap por bloques
de −565,73 a +250,44 TMB. Las bandas cuantílicas de 80 % y 90 % cubrieron 25/36 y 28/36,
respectivamente. Las bandas se anidan, contienen la estimación puntual y tienen límite
inferior no negativo. El [JSON final](../eval/ml/resultados.json) conserva las predicciones
por mes y especie y el detalle de cobertura.

## Uso

Exploración de tendencias, comparación con la referencia estacional y demostración
académica. El piloto estima Piura regional a un mes y ofrece referencias históricas
por puerto. Se limita a pota, concha de abanico y merluza, con historial inmediato
disponible. La evaluación no permite recomendar su uso operativo para asignar cuotas,
fiscalizar, estimar biomasa ni tomar decisiones sobre un puerto. Los episodios de pota
de mayor volumen concentran los errores y pueden quedar fuera de las bandas.

SHAP y permutación en validación destacan el desembarque del mes anterior. La importancia
describe el comportamiento del modelo ante las entradas observadas. El esfuerzo de pesca,
la disponibilidad en el mar y la cobertura del reporte pueden influir en la asociación.
