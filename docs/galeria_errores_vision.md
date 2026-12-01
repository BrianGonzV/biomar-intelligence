# Galería y análisis de errores visuales

**Estado:** evaluación real disponible; galería de imágenes no publicada. El
modelo seleccionado tiene predicciones de test y existe un Grad-CAM ilustrativo.
Las fotos permanecen localmente y no se publican aquí; las etiquetas esperan
revisión taxonómica independiente.

La galería futura debe seleccionar imágenes del test bloqueado y conservar
`image_id`, verdad de referencia adjudicada, predicción, top-k, confianza
calibrada, condición (ángulo/iluminación), resultado del rechazo y ruta protegida
al original. No publicar fotos sin autorización y licencia aplicables.

Categorías de análisis: confusiones entre clases, errores por ángulo,
iluminación, calidad y procedencia, predicciones erróneas de alta confianza,
imágenes no evaluables, clase fuera del catálogo y señales de shortcut learning
(fondo, caja, hielo, rótulo o patrón de captura). Una imagen con Grad-CAM muestra
una atribución aproximada del modelo, no una explicación taxonómica ni prueba de
causalidad.

## Resultados actuales

- Test: 72 imágenes; accuracy 0,917 y macro-F1 0,824. Matriz de confusión y
  predicciones por archivo en `eval/vision/resultados.json` y
  `eval/vision/predicciones_test.csv`.
- Recall por clase: concha de abanico 0,973, jurel 0,600 (3/5), merluza 0,700 y
  pota 1,000. El tamaño de jurel es insuficiente para inferir generalización.
- Con el umbral provisional τ=0,7226 se aceptaron 59/72 predicciones de test;
  no hubo errores entre las aceptadas. Esto no implica riesgo cero real.
- Existe una visualización Grad-CAM registrada en
  `eval/vision/gradcam_test.json`; es demostrativa y no una revisión de todos
  los errores ni de OOD.

No se declara una galería adjudicada: las etiquetas y los errores todavía
requieren revisión especializada y los binarios no son recuperables desde un
clon limpio por falta de remote DVC.
