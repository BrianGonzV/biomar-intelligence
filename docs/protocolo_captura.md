# Protocolo de captura de imágenes del piloto

**Estado: borrador para revisión del equipo y de la institución.** Responsable propuesto: Integrante 2. Relacionado con E1-P2-02 y E1-P2-04 del Plan Maestro v3. Su existencia no acredita una campaña, consentimientos firmados ni validación de especies.

## Objetivo y preparación

Obtener imágenes de recursos hidrobiológicos con metadatos suficientes para evaluar un clasificador, registrar sus limitaciones y evitar que fotos relacionadas lleguen a particiones diferentes. El catálogo de 3–5 especies y los criterios morfológicos se cerrarán con un especialista; POTA, CONCHA DE ABANICO y MERLUZA son candidatas del módulo tabular, no clases visuales ya validadas. La primera campaña tiene como meta de planificación al menos 150 fotos; el objetivo acumulado de la segunda es 350. Si no se alcanzan, registrar el alcance real.

Antes de salir a campo:

1. Revisar el protocolo, el [formato de consentimiento](formato_consentimiento_imagenes.md) y los permisos del lugar con la institución y las personas responsables. Establecer un contacto real para dudas y solicitudes. No capturar si no hay autorización aplicable.
2. Acordar dónde se guardarán originales, copias depuradas y formularios, quién tendrá acceso y el plazo de conservación. El repositorio todavía no tiene remoto DVC configurado y sus reglas actuales no protegen automáticamente las fotos: **no guardar fotografías ni formularios firmados dentro del repositorio** hasta acordar y configurar el almacenamiento.
3. Preparar cámara, iluminación, escala visible limpia, etiquetas de sesión y ejemplar, y registro de metadatos. Mantener separadas las claves de personas y los datos del dataset. No registrar nombres, teléfonos ni coordenadas personales en nombres de archivo.
4. Revisar con el especialista las categorías, rasgos y criterios de rechazo. Si la revisión sigue pendiente, registrar la etiqueta como provisional; no afirmar identificación definitiva.

## Registro en campo

1. Asignar un `sesion_id` único a cada jornada o visita, y un `ejemplar_id` único y estable a cada ejemplar. Si se fotografía de nuevo un ejemplar, mantener su ID aunque cambie la sesión. Si no puede saberse si dos fotos muestran el mismo ejemplar, registrar esa incertidumbre para revisión; no inventar IDs independientes.
2. Antes de fotografiar, confirmar las autorizaciones y evitar personas, rostros, placas, documentos, voces y marcas que permitan identificarlas. Si aparecen accidentalmente, separar la imagen para revisión y excluirla del conjunto hasta resolverlo. Mantener la foto íntegra para revisión restringida; no asumir que recortar o difuminar elimina todo dato identificable.
3. Para cada ejemplar, obtener al menos tres vistas cuando sea posible: lateral, dorsal y detalle de cabeza o aleta. Registrar vistas que no se pudieron tomar y el motivo. Capturar el organismo completo cuando corresponda y una escala sin tapar rasgos. No manipular animales vivos ni interferir con actividades del lugar sin autorización y supervisión apropiadas.
4. Variar luz, fondo, cámara y sesión de forma equilibrada entre clases cuando sea posible; no asociar una especie siempre con un mismo fondo o mercado. Registrar las condiciones reales. Evitar duplicar imágenes para aumentar artificialmente el conteo.
5. Conservar también, cuando estén autorizados y etiquetados, ejemplos difíciles: desenfoque, vista parcial, varios ejemplares o especies y organismos fuera del catálogo. Registrar el motivo de dificultad; su tratamiento como rechazo o exclusión debe decidirse con el especialista. No llamar «no identificable» a una imagen solo porque no se conoce aún la etiqueta.
6. Verificar legibilidad y correspondencia entre archivo y registro antes de abandonar el lugar. No descartar en silencio las fotos defectuosas: registrar su ID y el motivo de exclusión sin publicar su contenido.

## Metadatos mínimos por imagen

| Campo | Registro esperado |
|---|---|
| `imagen_id` y `archivo` | Identificador único y nombre sin datos personales; ruta relativa al almacenamiento acordado. |
| `sesion_id`, `ejemplar_id` | Códigos que permitan agrupar y detectar fotografías relacionadas; registrar incertidumbres. |
| `fecha_captura` | Fecha real; no inferirla si se desconoce. |
| `especie_propuesta`, `estado_etiqueta` | Nombre provisional y estado pendiente o verificado; conservar quién verificó mediante código, no datos personales públicos. |
| `angulo` | Lateral, dorsal, cabeza/aleta u otra vista descrita. |
| `luz`, `fondo`, `escala` | Condiciones observadas y presencia de escala; usar «desconocido» si corresponde. |
| `calidad`, `dificultad` | Calidad observada, desenfoque, oclusión, múltiples especies u otros problemas. |
| `origen`, `autorizacion_id` | Fuente o código de autorización; para terceros registrar licencia exacta y procedencia en el inventario. No incluir el formulario firmado. |
| `exif_revisado`, `observaciones` | Resultado de la revisión de metadatos y datos sensibles; describir faltantes y exclusiones. |

Este esquema es una guía de captura; el contrato validado de metadatos y los valores permitidos se desarrollarán en B2. No incluir en el CSV público datos de contacto ni coordenadas personales. Los campos desconocidos se registran explícitamente, sin rellenarlos con valores supuestos.

## EXIF, resguardo y preparación para análisis

- Revisar EXIF y otros metadatos incrustados antes de compartir. Pueden contener GPS, fecha, identificadores de dispositivo o autor; conservar solo lo necesario en el registro restringido y generar una copia depurada para el dataset compartible. Verificar la copia después de procesarla. El original permanece bajo las condiciones autorizadas.
- Guardar autorizaciones y la tabla que relaciona códigos con personas fuera del repositorio, con acceso limitado. El dataset utilizará únicamente códigos; no se publicarán consentimientos firmados ni datos sensibles.
- Registrar fecha, persona responsable y resultado de la revisión de integridad, identificación, duplicados y permisos. Cualquier solicitud de retiro se registrará con fecha y alcance; comunicar las limitaciones de retirar datos ya publicados, distribuidos o incorporados a modelos cuando corresponda, sin prometer una eliminación técnicamente imposible.
- Antes del entrenamiento, revisar duplicados exactos y similares y generar particiones agrupadas por ejemplar y sesión. Las fotos de un mismo ejemplar o de la misma sesión no deben cruzar entrenamiento, validación y test, incluso cuando los grupos queden conectados entre sí. La selección de hiperparámetros usa validación; el test se reserva para la evaluación final.

## Cierre de cada sesión

Registrar: fecha y lugar general autorizado; responsables por código; número real de ejemplares y fotos por especie provisional; ángulos faltantes; autorizaciones; incidentes; imágenes retenidas o excluidas; y ruta del almacenamiento acordado. Revisar el registro con quien corresponda. Dejar el acta y las cifras en estado pendiente hasta que la sesión ocurra.
