# Decisión de plataforma de anotación

**Decisión:** seleccionar **Label Studio** para el piloto `biomar-vision-v0`, sin instalarlo ni crear el proyecto todavía. Responsable de la decisión técnica: Integrante 2. Fecha de decisión: 2026-11-29.

## Contexto y alcance

El contrato actual requiere clasificar una imagen completa con un único taxón, registrar ángulo, luz, calidad, dificultades, una bandera de revisión y un comentario breve. No contempla aún cajas, polígonos, segmentación, vídeo ni predicciones de modelo. Los datos reales, el catálogo científico final y las anotaciones dobles todavía no existen.

## Comparación aplicada al piloto

| Criterio | Label Studio | CVAT | Resultado |
|---|---|---|---|
| Clasificación de imagen y atributos | Usa `Image` con controles `Choices` configurables por XML | Puede etiquetar a nivel de tarea mediante tags | Ambos sirven; Label Studio cubre el alcance con menos configuración específica |
| Contrato versionable | Una interfaz declarativa XML puede conservarse junto al catálogo | Requiere crear proyecto/tarea y etiquetas en la plataforma | Ventaja para Label Studio en esta fase sin infraestructura |
| Detección, segmentación y revisión visual avanzada | Posible, pero no es la necesidad actual | Es especialmente amplio para anotación visual, QA y formas geométricas | CVAT queda como alternativa si el alcance cambia |
| Instalación y datos reales | Pendiente de definir responsable, acceso y almacenamiento | También pendiente; no se instala por esta decisión | No se añaden dependencias al repositorio |

La selección se basa en la documentación oficial: Label Studio admite clasificación de imagen con `Image` y `Choices`, y una configuración XML por proyecto; CVAT ofrece tags para clasificación pero está orientado además a herramientas visuales, QA y anotación geométrica. No se compararon precios, rendimiento ni servicios alojados.

## Artefacto listo para importar

`configs/label_studio_vision.xml` implementa el contrato de `configs/anotacion_vision.yaml`. Al crear el proyecto:

1. Cargar el XML como configuración de etiquetado y comprobar que todos sus valores coincidan con el YAML.
2. Importar tareas solo cuando `image` apunte a un almacenamiento autorizado al que la instancia tenga acceso.
3. Crear rondas separadas para los dos anotadores y exportarlas antes de conciliar.
4. Conservar la versión del XML, la exportación original y el registro de acceso fuera de las imágenes del repositorio.

No se adjunta una tarea de muestra ficticia: una URL inventada o una imagen no autorizada ocultaría la condición pendiente más importante. La prueba automática verifica el XML frente al catálogo y al contrato, no frente a una instancia instalada.

## Condiciones para instalar o crear el proyecto

- Confirmar el administrador del servicio, ubicación de los archivos, copias de respaldo y control de acceso.
- Verificar licencias, consentimientos y ausencia de datos sensibles en cada imagen.
- Obtener la validación del especialista para clases y criterios de rechazo.
- Acordar los identificadores pseudónimos de anotadores y la muestra de doble anotación.

Reevaluar CVAT antes de migrar si se incorporan cajas, polígonos, segmentación, vídeo o una necesidad verificable de su flujo de QA. Esa reevaluación no invalida el catálogo ni los metadatos; requerirá un nuevo artefacto de interfaz y pruebas de importación/exportación.
