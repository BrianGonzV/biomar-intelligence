# Catálogo visual propuesto y revisión por especialista

**Estado: borrador.** Este documento y [clases.yaml](../configs/clases.yaml) no son un catálogo taxonómico aprobado, una decisión de entrenamiento ni evidencia de una reunión. Corresponden a la preparación de E1-P2-03 del Plan Maestro.

## Selección del piloto

El usuario seleccionó para visión **POTA**, **CONCHA DE ABANICO**, **MERLUZA** y **JUREL**. `NO_IDENTIFICABLE` es una salida de abstención, no una quinta clase de entrenamiento: se presenta cuando la confianza no supera el umbral calibrado o el ejemplar parece fuera del catálogo. La selección de especies no equivale a aprobación taxonómica; un nombre comercial puede no determinar por sí solo una especie científica. Las fichas del [inventario](inventario_imagenes.md) y los nombres científicos propuestos en el YAML requieren revisión especializada.

| ID propuesto | Etiqueta tabular | Estado | Pendiente |
|---|---|---|---|
| `pota` | POTA | Pendiente de validación | Alcance taxonómico, rasgos, fotos y confusiones. |
| `concha_de_abanico` | CONCHA DE ABANICO | Pendiente de validación | Alcance taxonómico, rasgos y presentación de los ejemplares. |
| `merluza` | MERLUZA | Pendiente de validación | Alcance taxonómico, rasgos y especies similares. |
| `jurel` | JUREL | Pendiente de validación | Alcance taxonómico, rasgos y especies similares. |

`configs/vision_clases.yaml` registra provisionalmente *Merluccius gayi* según la selección del usuario; la guía del corpus usa *Merluccius gayi peruanus*, por lo que la equivalencia queda expresamente pendiente. El modelo tabular sigue con tres especies: agregar JUREL a ese modelo requiere verificar datos y entrenar/evaluar una nueva versión. Esta actualización de catálogo no altera su artefacto existente ni constituye autorización de entrenamiento visual.

## «No identificable»: rechazo del modelo

La salida se obtiene por abstención: no emitir una especie si el modelo no supera el umbral calibrado o si hay indicios de que el ejemplar está fuera del catálogo. No es una clase que el modelo aprenda durante el entrenamiento. Las imágenes de baja calidad, con vista insuficiente o múltiples especies deben conservar su causa de revisión; no se convierten automáticamente en etiquetas de especie ni en ejemplos de entrenamiento.

No existe un umbral numérico validado. La calibración y la curva cobertura-riesgo requieren datos reales y una partición de validación; probar rechazo fuera de catálogo requiere imágenes pertinentes y autorizadas. La salida de rechazo no demuestra detección OOD ni reemplaza al especialista.

## Guion de revisión y acta pendiente

En la reunión real, registrar fecha, participante y su rol con el nivel de detalle autorizado; fuente de los criterios y ejemplos revisados; y acuerdos o desacuerdos sobre:

1. Los nombres científicos o grupos que corresponde asociar a cada nombre comercial y su vínculo con los datos tabulares.
2. Rasgos observables, vistas indispensables, confusiones frecuentes y límites de identificación según calidad y presentación.
3. Tratamiento de imágenes parciales, borrosas, con varios organismos o fuera del catálogo; evidencias mínimas y derivación a revisión humana.
4. Cambios necesarios al catálogo, disponibilidad de fotos autorizadas y responsabilidades para la anotación y doble revisión.

Después de una reunión efectiva, registrar el acta, actualizar el YAML con los acuerdos y la evidencia, y revisar la compatibilidad con el Integrante 1 y el contrato de integración del Integrante 4. Mientras no exista el acta, la tarea permanece parcial y los campos desconocidos se dejan vacíos o pendientes.
