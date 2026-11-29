# Contrato `identificar_especie`

**Estado: infraestructura sin modelo entrenado.** Relacionado con E2-P2-11 y E3-P2-05. `src/vision/identificar.py` valida una entrada antes de consultar un predictor y entrega estados explícitos para la interfaz. No identifica fotografías reales ni sustituye al especialista.

## Entrada admitida

`identificar_especie` recibe una ruta a un archivo regular JPG/JPEG, PNG o WebP. Comprueba extensión, tamaño en bytes, MIME real mediante Pillow, coincidencia entre extensión y MIME, carga segura y límite de píxeles. No lee EXIF para convertirlo en una etiqueta ni devuelve el contenido de la foto.

Los límites predeterminados son 10 MiB y 20 millones de píxeles. Son límites técnicos de protección, no criterios de calidad de entrenamiento. La aplicación debe comunicar los límites y permitir que una persona revise un caso rechazado cuando corresponda.

## Estados de salida

| Estado | Significado para la interfaz |
|---|---|
| `entrada_invalida` | Archivo ausente, extensión/MIME incoherente, tamaño o dimensiones no permitidos. Solicitar un archivo válido. |
| `imagen_corrupta` | No fue posible decodificar una imagen válida. No volver a enviar el mismo archivo; conservar evidencia solo en almacenamiento autorizado. |
| `modelo_no_cargado` | La entrada es válida, pero no hay modelo aprobado disponible. Mostrar estado vacío, no una predicción. |
| `modelo_invalido` | El predictor devolvió una respuesta que no cumple el catálogo/contrato. Registrar el fallo técnico y revisar. |
| `rechazada` | No hay clase propuesta, se devolvió `no_identificable` o la confianza queda bajo un umbral explícito. Derivar a revisión humana. |
| `identificada` | Propuesta de clase del catálogo con confianza. Sigue siendo una salida del modelo, no una confirmación taxonómica definitiva. |

Un predictor futuro debe devolver `especie` del catálogo vigente y `confianza` entre 0 y 1. Un umbral de rechazo solo puede activarse cuando esté validado; por defecto es `None` para no fijar una política sin especialista.

## Integración pendiente

Integrante 4 debe acordar la forma de transportar el archivo y presentar estos estados. Integrante 2 aportará un predictor, versión de modelo, calibración y model card únicamente cuando haya fotos autorizadas, splits y evaluación real. Los eventos y archivos sensibles no se guardan en el repositorio.
