# Costo de error y métricas de aceptación para visión

**Estado: borrador pendiente de especialista y de resultados reales.** Relacionado con E1-P2-11. Esta política no modifica `docs/metricas_aceptacion.md`, que corresponde al modelo tabular del Integrante 1.

`configs/criterios_vision.yaml` mantiene los criterios versionables y `src/vision/metricas.py` calcula métricas sobre etiquetas reales/predichas ya disponibles. No hay un modelo, test visual, umbral de confianza, curva de cobertura-riesgo ni valor de métrica real en este repositorio.

## Qué errores importan

| Caso | Severidad provisional | Tratamiento previsto |
|---|---|---|
| Una imagen fuera del catálogo se acepta como especie | Alta | No usar la identificación de forma autónoma; revisar rechazo, catálogo y datos fuera de distribución. |
| Se acepta una especie equivocada | Alta | Revisar confusión, etiqueta, procedencia y rasgos con especialista. |
| Se rechaza un ejemplar identificable | Media | Revisar la pérdida de cobertura y la calibración; la salida se deriva a revisión humana. |
| Se rechaza correctamente una imagen difícil | Baja | Registrar la carga de revisión, sin tratar la abstención correcta como identificación fallida. |

La severidad es ordinal: no asigna montos, sanciones, cuotas ni decisiones regulatorias. Los umbrales se mantienen en `null` hasta que el especialista defina las consecuencias reales de las confusiones y exista un test independiente.

## Métricas que se reportarán

- **Macro-F1** será la medida principal para no ocultar bajo desempeño de clases menos frecuentes.
- **Macro-recall** y **recall por clase** mostrarán qué especies se omiten.
- **Matriz de confusión** mostrará pares de clases confundidos y los casos de `no_identificable`.
- **Cobertura de rechazo y riesgo selectivo** se calcularán cuando el modelo emita confianza y haya casos fuera del catálogo o difíciles validados.
- **Intervalos bootstrap** y resultados por `angulo` y `luz` se añadirán solo sobre el test bloqueado y con tamaños de muestra reportados.

Exactitud global se conserva como contexto, no como criterio único. No se compararán modelos en el test para elegir hiperparámetros ni se reportarán cifras sin el conjunto de evaluación fijado.

## Reglas de aceptación futuras

Antes de declarar que un modelo es aceptable, el equipo debe documentar: versión del catálogo, fotos y exclusiones, deduplicación, split sin fuga, acuerdo de etiquetas, modelo/checkpoint, protocolo de inferencia y tamaño del test. Después, especialista y equipo deben aprobar umbrales para Macro-F1, recall de cada clase, cobertura de rechazo y riesgo. Un resultado que oculte una clase, ignore rechazos o no conserve el test queda como experimental.

Los resultados se discutirán como apoyo a identificación y aprendizaje, no como veredicto taxonómico, comercial, legal o de fiscalización.
