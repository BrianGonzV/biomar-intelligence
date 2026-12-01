# Datos de imágenes del proyecto

El entorno local contiene 376 fotografías candidatas en `darwin_core_archive/`; sus
archivos están ignorados por Git. `metadata.csv` registra 192 imágenes de concha de
abanico, 48 de merluza, 101 de pota y 35 de jurel. Un clon del repositorio no incluye
los binarios y no hay un remoto DVC configurado para distribuirlos.

El responsable del proyecto confirmó que las imágenes pasaron control de calidad y
que sus autores dieron consentimiento; las filas registran esa confirmación. Esto
no reemplaza la revisión taxonómica, las dos rondas de anotación ni la verificación
individual de licencias. Al corte de la auditoría, 0 imágenes están autorizadas
para modelado. `NO_IDENTIFICABLE` es una salida de abstención, no una clase de
entrenamiento.

`file_path` se resuelve desde esta carpeta. Ejecuta
`uv run python -m src.vision.prepare` para producir la auditoría y candidatos de
duplicado. El split agrupa los candidatos visuales para impedir fugas y se detiene
si un grupo reúne etiquetas de especies distintas. Los originales grandes se
conservan; las copias reducidas y su manifiesto local se guardan bajo `reducidas/`
y `eval/vision/imagenes_redimensionadas.json`.
