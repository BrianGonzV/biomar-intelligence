# Contrato `identificar_especie`

**Estado: prototipo entrenado y umbral provisional integrado.** Relacionado con E2-P2-11 y E3-P2-05. El panel puede cargar el checkpoint local y proponer una de cuatro especies; la predicción no sustituye al especialista ni está aprobada para uso operativo. El checkpoint y sus límites se describen en `docs/model_card_vision.md`.

## Entrada admitida

El panel usa `src.vision.inference.identificar_especie`, que acepta bytes, archivo tipo stream o ruta JPG/JPEG, PNG o WebP. Comprueba extensión, tamaño en bytes, MIME real mediante Pillow, coincidencia entre extensión y MIME, carga segura y límite de píxeles. No lee EXIF para convertirlo en una etiqueta ni devuelve el contenido de la foto.

Los límites predeterminados son 10 MiB y 20 millones de píxeles. Son límites técnicos de protección, no criterios de calidad de entrenamiento. La aplicación debe comunicar los límites y permitir que una persona revise un caso rechazado cuando corresponda.

## Estados de salida del panel

| Estado | Significado para la interfaz |
|---|---|
| `noevaluable` | Archivo ausente/ilegible, extensión/MIME incoherente, tamaño o dimensiones no permitidos. Solicitar revisar la entrada. |
| `modelo_no_cargado` | La entrada es válida, pero no hay checkpoint. Mostrar estado vacío, no una predicción. |
| `error_inferencia` | Fallo al cargar o ejecutar el checkpoint. Registrar el error y no mostrar una predicción. |
| `no_identificable` | El modelo se abstuvo porque la confianza no supera el umbral provisional. Derivar a revisión humana; no significa que se haya validado detección fuera de catálogo. |
| `ok` | Propuesta de clase del catálogo con confianza. Sigue siendo una salida del modelo, no una confirmación taxonómica definitiva. |

La salida `fuerade_catalogo` está reservada para una evaluación explícita de ese estado; un score bajo solo produce abstención y no demuestra detección OOD. El umbral provisional se eligió en validation (τ=0,7226); no cuenta como umbral aprobado por especialista ni validado en campo. Si el checkpoint/calibración no está disponible, el panel se abstiene y no propone especie.

`src.vision.identificar` mantiene un contrato adaptable de entrada con estados propios; no es la implementación invocada por el panel Streamlit.

## Integración y límites pendientes

El panel ya puede invocar el predictor local; la integración de extremo a extremo
con el agente, RAG filtrado por especie y revisión humana real sigue pendiente.
Conservar eventos y archivos sensibles fuera del repositorio. La evidencia
actual de clasificación visual aislada está en `docs/pruebas/escenario_1.md`.
