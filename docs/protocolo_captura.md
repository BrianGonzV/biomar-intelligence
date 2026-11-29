# Protocolo de captura de imágenes de recursos hidrobiológicos

**Estado: borrador para revisión institucional y taxonómica.** Responsable
propuesto: Integrante 2. Relacionado con E1-P2-02 y E1-P2-04 del Plan Maestro
v3. Este protocolo no acredita una campaña, permisos, consentimientos firmados
ni etiquetas validadas.

## Objetivo y alcance

Obtener imágenes trazables para estudiar y evaluar el clasificador visual. Las
clases vigentes se enumeran en [`configs/vision_clases.yaml`](../configs/vision_clases.yaml);
su estado taxonómico sigue propuesto hasta que lo revise una persona especialista.
No se debe presentar una predicción del modelo como validación de la etiqueta.

Las metas de planificación son al menos 150 fotos en la primera campaña y 350
acumuladas en la segunda. Si no se alcanzan, se informa el número real y las
limitaciones; no se duplican imágenes para inflar el conteo.

## Preparación, permisos y resguardo

1. Revisar el [formato de consentimiento](formato_consentimiento_imagenes.md)
   y obtener los permisos aplicables del titular del ejemplar, del lugar y de
   cualquier persona que pudiera aparecer. No capturar si falta autorización.
2. Acordar responsables, acceso, conservación y almacenamiento antes de la
   campaña. El repositorio ignora las fotografías por defecto; no agregar
   imágenes ni consentimientos firmados al repositorio. Usar almacenamiento
   privado o DVC solo después de comprobar que está aprobado y configurado.
3. Preparar cámara, iluminación, escala limpia, identificadores opacos para
   ejemplar y sesión, y una copia del esquema de metadatos. Mantener separada
   cualquier clave que relacione esos códigos con personas.
4. Acordar con el especialista las clases, caracteres diagnósticos, casos
   ambiguos y criterios de rechazo. Mientras esto siga pendiente, las etiquetas
   son provisionales y no se usan como referencia validada ni para entrenamiento.

## Captura en campo

1. Asignar un `specimen_id` estable a cada ejemplar y un `session_id` a cada
   jornada o visita. Mantener el mismo ID si se vuelve a fotografiar el mismo
   ejemplar. Si no se puede determinar si dos fotos corresponden al mismo
   ejemplar, registrar la incertidumbre para revisión; no inventar IDs distintos.
2. Evitar rostros, voces, documentos, matrículas, nombres y otros datos
   identificables. Si aparecen, separar la imagen para revisión restringida y
   no incluirla en el conjunto compartible hasta resolverlo. Recortar o difuminar
   no garantiza por sí solo que se eliminen todos los datos identificables.
3. Cuando sea posible y seguro, obtener al menos tres vistas por ejemplar:
   lateral, dorsal y detalle de cabeza, aletas, valvas u otros caracteres que
   indique el especialista. Incluir el ejemplar completo y una escala sin tapar
   rasgos. Registrar las tomas no realizadas y el motivo.
4. Variar luz, fondo, cámara y sesión entre clases cuando sea posible; registrar
   las condiciones reales. No asociar sistemáticamente una clase con un único
   fondo o lugar. No manipular animales vivos ni interferir con actividades sin
   autorización y supervisión apropiadas.
5. Conservar, cuando estén autorizados, ejemplos difíciles y fuera del
   catálogo. Registrar la causa de desenfoque, oclusión, vista parcial o
   múltiples ejemplares. Usar `NO_IDENTIFICABLE` solo cuando los caracteres
   visibles no permitan una asignación responsable, según los criterios del
   especialista; no usarla simplemente porque la etiqueta aún se desconoce.
6. Antes de dejar el lugar, comprobar que cada archivo se abre y corresponde
   a su registro. Anotar los archivos defectuosos o excluidos y el motivo; no
   borrarlos en silencio.

## Metadatos

Usar las columnas existentes en
[`data/raw/images/metadata_template.csv`](../data/raw/images/metadata_template.csv);
no sustituir sus nombres por otro esquema en este protocolo.

| Campo | Qué registrar |
|---|---|
| `image_id` | Identificador único, sin nombre de persona, especie o ubicación. |
| `file_path` | Ruta relativa a `data/raw/images/` dentro del almacenamiento acordado. |
| `species_label` | ID de clase de `vision_clases.yaml`; no tratarlo como verificado hasta la revisión especialista. |
| `specimen_id`, `session_id` | Códigos opacos que permitan agrupar fotografías relacionadas. |
| `angle` | Vista observada; usar una descripción consistente, por ejemplo `lateral`, `dorsal`, `head_detail`, `fin_detail` u `other`. |
| `lighting` | Condición observada; por ejemplo `diffuse`, `mixed`, `low` o `glare`. |
| `source`, `license` | Procedencia y licencia exacta; no asumir que la autorización de captura cubre redistribución. |
| `consent_status` | `pending` hasta verificar permisos; registrar `granted` solo para los usos autorizados y comprobados; usar `restricted` si aplica una limitación. |
| `capture_date` | Fecha real de captura; no inferirla de EXIF si se desconoce. |
| `image_quality`, `quality_note` | Estado y causa observada; por ejemplo, `pending`, `evaluable` o `noevaluable` con nota. |

La plantilla autogenerada no equivale a metadatos completados o revisados.
Mientras el esquema no tenga un campo de verificación taxonómica, registrar las
revisiones en un acta separada y excluir del entrenamiento las etiquetas sin
verificar. No incluir nombres, teléfonos, coordenadas personales ni formularios
firmados en el CSV.

## EXIF, privacidad y originales

- Revisar EXIF y otros metadatos incrustados: pueden incluir GPS, fecha,
  dispositivo o autor. Conservar el original bajo acceso restringido según la
  autorización y crear derivados depurados antes de compartir. Verificar los
  derivados después del procesamiento.
- Guardar consentimientos firmados y cualquier tabla que vincule códigos con
  personas fuera del repositorio y con acceso limitado. Registrar en el dataset
  solo el estado y una referencia interna no identificable.
- Registrar responsable, fecha y resultado de la revisión de integridad,
  permisos, duplicados e identificación. Si se solicita retirar material,
  documentar el alcance y explicar las limitaciones cuando una copia ya fue
  publicada o un modelo ya fue entrenado; no prometer una eliminación imposible.

## Calidad, duplicados y particiones

Revisar duplicados exactos y similares antes de entrenar. Agrupar las fotos del
mismo ejemplar y de sesiones relacionadas para que no se distribuyan entre
entrenamiento, validación y test. Resolver los grupos conectados antes de
generar particiones. Usar validación para seleccionar hiperparámetros y reservar
el test para la evaluación final. Mantener la lista de exclusiones y sus motivos.

## Cierre de cada sesión

Registrar fecha y lugar general autorizado, responsables mediante códigos,
número real de ejemplares y fotos por etiqueta propuesta, vistas faltantes,
permisos, incidentes, archivos retenidos o excluidos y ubicación del
almacenamiento aprobado. Revisar el acta con las personas responsables. Dejar
las cifras y etiquetas como pendientes hasta que la sesión y sus revisiones
ocurran efectivamente.
