# Calibración y rechazo de visión

**Estado: calibración ejecutada en el prototipo; validación operativa/especializada pendiente.** Relacionado con E2-P2-08. Se calibró el modelo seleccionado con validation: Temperature Scaling T=1,3821 y umbral experimental τ=0,7226. No constituye evidencia de calibración en campo.

`src/vision/calibracion.py` ofrece softmax estable, NLL, ECE, ajuste de una temperatura global y curva cobertura-riesgo. El ajuste busca minimizar NLL en un conjunto de validación ya separado; nunca usa el test final para escoger temperatura o umbral.

## Evidencia y límites actuales

- El modelo elegido por validation es ResNet18 con embeddings ImageNet congelados
  y regresión logística balanceada. El test final obtuvo ECE=0,080.
- El umbral 5 % de riesgo observado y 50 % de cobertura mínima fue elegido por
  el usuario como criterio experimental. Con τ=0,7226, validation aceptó 62/72
  (riesgo 3/62 = 4,8 %) y test 59/72 (0 errores aceptados).
- El umbral se escogió en validation, no en test. Test tiene 72 fotos y solo
  cinco jureles; 0 errores observados no significa riesgo cero.
- `NO_IDENTIFICABLE` es abstención por confianza; esto no acredita detección de
  imágenes fuera de catálogo.

## Flujo de evaluación

1. Fijar catálogo, exclusiones, deduplicación y split sin fuga.
2. Entrenar el modelo solo con entrenamiento y obtener logits en validación.
3. Ajustar la temperatura en validación y registrar versión de modelo, datos, semilla, límites e iteraciones.
4. Examinar ECE y curva cobertura-riesgo junto con casos `no_identificable` y
   fuera del catálogo revisados por especialista.
5. Confirmar con especialista el costo de error y decidir si se conserva el
   umbral experimental; no tratar la selección del usuario como aval taxonómico.
6. Evaluar una sola vez en el test bloqueado con temperatura y umbral fijados.

ECE y NLL no sustituyen recall por clase, Macro-F1, la matriz de confusión ni la revisión de errores. La curva informa cobertura y tasa de error de las predicciones aceptadas; una cobertura de cero se expresa con riesgo `null`, no como riesgo cero.

Los tests sintéticos verifican aritmética y validaciones. No representan
especies ni sustituyen la evaluación real; los resultados reales de este
experimento y sus restricciones constan en `eval/vision/resultados.json` y
`docs/model_card_vision.md`.
