# Galería y análisis de errores visuales

**Estado:** no hay modelo ni test visual; no se presentan ejemplos ni métricas ficticias.

La futura galería de evaluación debe seleccionar imágenes reales del test independiente y conservar `image_id`, verdad de referencia adjudicada, predicción, top-k, confianza calibrada, condición (ángulo/iluminación), resultado del rechazo y ruta protegida al original. No publicar fotos sin autorización/licencia.

Categorías de análisis previstas: confusiones entre clases, errores por ángulo, iluminación, calidad y procedencia, predicciones erróneas de alta confianza, imágenes no evaluables, clase fuera del catálogo y señales de shortcut learning (fondo, caja, hielo, rótulo o patrón de captura). Toda imagen explicativa con Grad-CAM debe mostrar que es una atribución aproximada del modelo, no una explicación taxonómica ni prueba de causalidad.

## Resultados actuales

No disponibles: no existen imágenes etiquetadas, checkpoint visual, predicciones de test ni Grad-CAM. El archivo se actualizará únicamente con resultados reproducibles de `eval/vision/`.
