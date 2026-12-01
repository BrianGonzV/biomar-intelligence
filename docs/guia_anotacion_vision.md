# Guía de anotación de imágenes para visión

**Estado: borrador operativo pendiente de validación por especialista.** Responsable propuesto: Integrante 2. Relacionado con E1-P2-05 y E1-P2-06 del Plan Maestro v3. Esta guía prepara el flujo; no acredita que exista un proyecto en Label Studio/CVAT, imágenes anotadas, dos anotadores ni un valor de κ.

La configuración legible por máquina está en `configs/anotacion_vision.yaml`. Sus clases proceden de `configs/clases.yaml` y deben cambiarse juntas solamente después del acta del especialista. El alcance actual es **clasificación de imagen**, no segmentación ni cajas delimitadoras.

`no_identificable` es una etiqueta de referencia para revisión/evaluación, no una clase que se entrena. En la aplicación, la salida de no identificación se activa por abstención con el umbral calibrado del modelo o por fuera de catálogo.

## Preparación del proyecto

1. Usar la plataforma seleccionada, Label Studio, y crear el proyecto `biomar-vision-v0` solo después de contar con imágenes autorizadas y metadatos validados. La decisión y su condición de reversión están en `docs/decision_plataforma_anotacion.md`.
2. Importar exclusivamente archivos con `estado_dataset=pendiente` o `aprobada`; excluir los retenidos, excluidos o que contengan datos sensibles.
3. Mantener el nombre de archivo como `imagen_id`; no incorporar nombres, teléfonos, correos ni coordenadas precisas en la tarea.
4. Cargar `configs/label_studio_vision.xml` y comprobar que los campos, opciones y reglas coincidan con `configs/anotacion_vision.yaml`. Toda adaptación de interfaz debe conservar los identificadores de opción, sin traducirlos ni crear clases nuevas.
5. Asignar cada imagen a una ronda y a un `anotador_id_pseudonimo`. Exportar las respuestas de cada ronda antes de cualquier conciliación.

## Cómo etiquetar una imagen

Primero observe la imagen completa y sus metadatos no sensibles. Registre un único `taxon`:

| Opción | Cuándo usarla |
|---|---|
| `pota`, `concha_de_abanico`, `merluza` | Solo cuando los rasgos definidos y validados por el especialista permiten proponer una de esas clases. La salida sigue siendo provisional, no una identificación científica definitiva. |
| `no_identificable` | El anotador no puede asignar una especie de referencia con la evidencia visible; reservar estos casos para revisión y evaluación del rechazo, no para el entrenamiento supervisado de especies. |

Luego registre `angulo`, `luz`, `calidad` y una o más `dificultades`. Seleccione únicamente `ninguna` cuando no aplique ninguna otra dificultad. Si hay una duda taxonómica o se detecta un caso no descrito, active `requiere_revision_especialista` y explique el motivo sin incorporar datos personales en el comentario.

No se debe completar un campo por inferencia desde el nombre del archivo, una etiqueta previa, la ubicación o la expectativa de balancear clases. Una captura borrosa no se descarta automáticamente: se marca su dificultad y se usa `no_identificable` solo si los rasgos ya no permiten una propuesta responsable.

## Doble anotación y conciliación

Las dos personas anotan de forma independiente las mismas imágenes de la muestra acordada, sin ver las respuestas de la otra. Cada exportación debe conservar `imagen_id`, `anotador_id_pseudonimo` y `ronda`. Antes de conciliar:

1. Validar que ambas rondas contienen el mismo conjunto de `imagen_id` y una sola respuesta taxonómica por imagen.
2. Calcular κ de Cohen para `taxon`, incluyendo `no_identificable` como respuesta válida.
3. Registrar el tamaño de muestra, la fecha, el software y las discrepancias, sin sustituir los archivos de anotación originales.
4. Solo después del cálculo, revisar desacuerdos con el especialista y generar una versión conciliada trazable a las dos rondas.

No hay un umbral de aceptación en este borrador: debe calibrarse con datos de validación representativos y documentarse antes de usar el rechazo en una evaluación final.

## Salida y control de calidad

La exportación debe poder relacionarse con `src/vision/metadatos.py`: el taxón propuesto corresponde a `especie_propuesta`; la verificación y la aprobación del dataset se realizan fuera de la interfaz de anotación. Una imagen marcada como `no_identificable` no recibe `especie_propuesta` al consolidarse.

Antes de importar una exportación al repositorio, revisar rutas, duplicados, opciones desconocidas, campos vacíos, datos sensibles y conservación de las dos rondas. Las imágenes y exportaciones reales no se agregan hasta confirmar licencias, consentimiento y la política de almacenamiento del equipo.

## Pendientes para cerrar E1-P2-05 y E1-P2-06

- Validar el catálogo, los rasgos y los criterios de rechazo con especialista.
- Seleccionar e instalar una única plataforma de anotación; configurar y conservar evidencia del proyecto creado.
- Incorporar fotos autorizadas y crear las dos rondas independientes.
- Calcular y documentar κ, discrepancias y conciliación a partir de datos reales.
