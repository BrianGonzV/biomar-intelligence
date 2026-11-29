# Calibración y rechazo de visión

**Estado: funciones verificadas con logits sintéticos; sin modelo ni resultados reales.** Relacionado con E2-P2-08. Esta infraestructura no fija un umbral de rechazo ni demuestra que una confianza esté calibrada para BioMar.

`src/vision/calibracion.py` ofrece softmax estable, NLL, ECE, ajuste de una temperatura global y curva cobertura-riesgo. El ajuste busca minimizar NLL en un conjunto de validación ya separado; nunca usa el test final para escoger temperatura o umbral.

## Flujo previsto con evidencia real

1. Fijar catálogo, exclusiones, deduplicación y split sin fuga.
2. Entrenar el modelo solo con entrenamiento y obtener logits en validación.
3. Ajustar la temperatura en validación y registrar versión de modelo, datos, semilla, límites e iteraciones.
4. Examinar ECE y la curva cobertura-riesgo junto con casos `no_identificable` y fuera del catálogo revisados por especialista.
5. Acordar el umbral de rechazo con especialista según el costo de error; documentarlo en `configs/criterios_vision.yaml` con evidencia.
6. Evaluar una sola vez en el test bloqueado con la temperatura y umbral fijados.

ECE y NLL no sustituyen recall por clase, Macro-F1, la matriz de confusión ni la revisión de errores. La curva informa cobertura y tasa de error de las predicciones aceptadas; una cobertura de cero se expresa con riesgo `null`, no como riesgo cero.

Los ejemplos sintéticos de prueba únicamente verifican aritmética y validaciones. No representan especies, fotografías, distribución de clases, calibración ni desempeño del proyecto.
