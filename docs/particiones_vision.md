# Particiones de visión sin fuga

**Estado: infraestructura y pruebas sintéticas; no existe una partición del dataset real.** Relacionado con E1-P2-08 y E2-P2-03 del Plan Maestro v3. Ningún porcentaje descrito aquí acredita todavía balance de clases ni evaluación de un modelo.

`src/vision/splits.py` construye componentes conectados usando `ejemplar_id` y `sesion_id`. Por ejemplo, si un ejemplar aparece en dos sesiones y una de esas sesiones comparte otro ejemplar, las cuatro entidades quedan en un mismo componente. El componente completo recibe un único split; así se previene tanto la fuga directa como la indirecta.

La asignación usa objetivos 70/15/15 para entrenamiento, validación y prueba, una semilla explícita y una función de costo que aproxima tamaño y clases por split. Son objetivos, no garantía de proporciones exactas: con pocos componentes o grupos grandes el equilibrio posible puede diferir. El validador exige al menos un componente en cada split y rechaza cualquier fuga.

## Formato y ejecución futura

`data/plantillas/vision_split.csv` define la salida canónica: `imagen_id`, `ejemplar_id`, `sesion_id`, `especie_propuesta` y `split`. La entrada debe provenir solo de imágenes autorizadas con taxón incluido en el catálogo vigente. Las imágenes `no_identificable`, retenidas, excluidas o no verificadas no deben entrar en el conjunto de entrenamiento.

Antes de fijar la versión real:

1. Ejecutar la deduplicación y registrar las decisiones de exclusión.
2. Consolidar metadatos, confirmar `ejemplar_id` y `sesion_id`, y guardar los parámetros de la asignación, incluida la semilla.
3. Generar `data/splits/vision_split.csv`, ejecutar `validar_sin_fuga` y conservar su resumen.
4. Revisar distribución, fotos similares y casos límite antes de entrenar; rehacer el split final después de la segunda campaña y la rededuplicación.

No se deben mover imágenes entre splits para mejorar resultados en test. El test se reserva para la evaluación final y cualquier ajuste se decide solo con entrenamiento y validación.
