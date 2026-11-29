# Esquema de metadatos de visión

`src.vision.metadatos.MetadataImagen` es el contrato de las filas compartibles del futuro dataset. No hay `metadata.csv` real en el repositorio: las pruebas usan registros sintéticos para verificar reglas, no representan fotografías ni una campaña.

## Campos y privacidad

El esquema exige `imagen_id`, `sesion_id`, `ejemplar_id`, fecha, categoría visual, calidad, origen, revisión EXIF y estado de uso. `archivo` debe ser una ruta relativa segura bajo `imagenes/`, con un nombre codificado sin espacios ni caracteres que normalmente identifiquen a una persona. El contrato no tiene campos para nombres, teléfono, correo, dirección, coordenadas precisas ni formularios firmados. Esa ausencia no demuestra que una imagen esté libre de información personal: debe revisarse contenido y EXIF antes de compartirla.

Para captura propia, `autorizacion_id` es un código interno y no el consentimiento. Para fuentes externas se exigen `referencia_origen`, `autor_fuente` y `referencia_derechos` HTTPS para conservar procedencia, atribución y condiciones. Un registro `aprobada` exige etiqueta verificada, EXIF revisado y ausencia de datos sensibles detectados. La validación verifica los estados declarados, no reemplaza la revisión humana ni prueba que una URL siga vigente.

## Etiquetas y estado

`especie_propuesta` usa los IDs del catálogo actual (`pota`, `concha_de_abanico`, `merluza`), aun cuando ese catálogo sea un borrador pendiente de especialista. Una etiqueta pendiente o verificada necesita uno de esos IDs. `no_identificable` no tiene especie propuesta. Si el catálogo cambia, revisar las filas existentes y sus particiones antes de entrenar.

`estado_dataset` separa `pendiente`, `retenida`, `excluida` y `aprobada`. Una imagen con EXIF o contenido sensible no se aprueba. Las dificultades almacenan calidad o ambigüedad observada; `ninguna` no se combina con otros valores. Estos valores no sustituyen el futuro contrato de anotación ni el criterio definitivo de rechazo.

## Integración

Usar `validar_registros(filas)` antes de crear particiones y `resumen_metadatos(filas)` para controles de calidad. La función evita IDs y rutas repetidos y comprueba que cada especie propuesta pertenezca al catálogo cargado. El futuro módulo de deduplicación y los splits deberán conservar `ejemplar_id` y `sesion_id`; no deben cambiar esos códigos para hacer que el test parezca independiente.

Las fotos y el CSV real permanecen fuera del repositorio hasta que se acuerde el almacenamiento. `data/raw/images/` está ignorado por Git para evitar cargas accidentales; al decidir el almacenamiento se debe documentar cómo se versionan los datos y cómo se recuperan de forma autorizada.
