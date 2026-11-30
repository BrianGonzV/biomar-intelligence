# Model card — clasificación visual de recursos hidrobiológicos

**Estado: no hay modelo visual entrenado.** `eval/vision/modelo.pt` no existe y no hay un dataset fotográfico etiquetado en el repositorio. Por tanto, no se informan arquitectura seleccionada, métricas ni confianza calibrada obtenida.

## Uso previsto

Prototipo académico de asistencia para clasificar imágenes de ejemplares visibles de especies del catálogo, sujeto a revisión humana. No usar para sanción, fiscalización, estimación de biomasa/captura, certificación comercial o identificación concluyente.

## Clases candidatas

Pota, concha de abanico, merluza y `NO_IDENTIFICABLE` están propuestas en `configs/vision_clases.yaml`. La revisión taxonómica por especialista y los rasgos diagnósticos siguen pendientes. Una clase fuera de catálogo debe rechazarse; el estado `fuerade_catalogo` por umbral de confianza es un rechazo pragmático, no un detector OOD validado.

## Datos, entrenamiento y evaluación

Sin imágenes registradas, licencias verificadas, consentimientos, doble anotación, split por ejemplar/sesión, entrenamiento, validación o test. Cuando exista información, documentar sus fuentes, balance, exclusiones, transfer learning, modelo de referencia, semilla, hashes, hardware, hiperparámetros y evaluación independiente por clase, ángulo e iluminación. Ajustar temperatura y umbral solo con validación.

## Contrato de inferencia

`src.vision.identificar_especie` devuelve `ResultadoIdentificacion` Pydantic con especie, confianza, top-k, estado, referencia de Grad-CAM, model_id, hash de entrada y advertencias. Estados: `ok`, `noevaluable`, `fuerade_catalogo`, `modelo_no_cargado` y `error_inferencia`. La carga del checkpoint es explícita y no descarga pesos automáticamente. El campo de confianza solo es calibrado si el paquete contiene una temperatura ajustada sobre validación; si falta, la API lo advierte.

## Limitaciones

No hay base para afirmar precisión, robustez, calibración, tiempo de respuesta o generalización en condiciones reales. El umbral de rechazo debe seleccionarse con un objetivo documentado y datos de validación, no inferirse de un score alto. Grad-CAM describe sensibilidad local del modelo y no confirma caracteres anatómicos.
