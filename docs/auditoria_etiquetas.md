# Auditoría de etiquetas visuales

**Estado: pendiente de datos y anotadores.** No hay imágenes ni anotaciones visuales en el repositorio. No se calculan Kappa, discrepancias ni tasa de adjudicación.

## Procedimiento planificado

1. Congelar una muestra con `image_id` y metadatos, incluyendo por clase y condición fotográfica cuando el volumen lo permita.
2. Dos anotadores trabajan independientemente y sin ver la decisión de la otra persona.
3. Exportar las tareas de Label Studio en JSON, preservar la identidad seudonimizada del anotador y extraer resultados mediante `src/vision/annotations.py`.
4. Calcular Cohen's Kappa para etiquetas nominales sobre imágenes con dos anotaciones completas usando `acuerdo_anotadores`; informar n, clases y política de exclusión.
5. Registrar tabla de discrepancias por imagen, etiquetas iniciales, adjudicación, evidencia taxonómica y responsable de la resolución.
6. Escalar identificaciones dudosas a especialista; no convertir desacuerdos no resueltos en etiqueta cierta.

## Registro

| Fecha | Versión de clases | n doblemente anotado | Kappa | Discrepancias | Adjudicó | Evidencia |
|---|---|---:|---:|---:|---|---|
| — | — | — | No calculado | No disponible | — | No hay anotaciones |

El valor de Kappa se calculará a partir de dos etiquetas independientes por imagen. Las etiquetas adjudicadas no deben sustituir las originales. La clase `PENDIENTE_REVISION` se excluye del entrenamiento hasta resolver la etiqueta; `NO_IDENTIFICABLE` debe reservarse para causas explícitas y consistentes.
