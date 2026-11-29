# Catálogo visual propuesto y revisión por especialista

**Estado: borrador.** Este documento y [clases.yaml](../configs/clases.yaml) no son un catálogo taxonómico aprobado, una decisión de entrenamiento ni evidencia de una reunión. Corresponden a la preparación de E1-P2-03 del Plan Maestro.

## Propuesta inicial

Las etiquetas comerciales **POTA**, **CONCHA DE ABANICO** y **MERLUZA** se toman de `src.ml.features.ESPECIES_OBJETIVO` para facilitar la futura conexión con los datos de desembarques. Son candidatas: un nombre comercial puede no determinar por sí solo una especie científica. No se asignan nombres científicos ni rasgos morfológicos hasta contar con evidencia y revisión especializada. Las fichas del [inventario](inventario_imagenes.md) no validan el catálogo.

| ID propuesto | Etiqueta tabular | Estado | Pendiente |
|---|---|---|---|
| `pota` | POTA | Pendiente de validación | Alcance taxonómico, rasgos, fotos y confusiones. |
| `concha_de_abanico` | CONCHA DE ABANICO | Pendiente de validación | Alcance taxonómico, rasgos y presentación de los ejemplares. |
| `merluza` | MERLUZA | Pendiente de validación | Alcance taxonómico, rasgos y especies similares. |

La versión 1 del archivo de configuración no autoriza cargar un modelo ni asignar etiquetas automáticamente. La correspondencia con el módulo tabular deberá revisarse si el especialista recomienda otras clases, fusiones o grupos.

## «No identificable»: criterio para discusión

Propuesta: no emitir una identificación cuando falten rasgos visuales suficientes, la calidad o el ángulo impidan una evaluación confiable, haya varias especies sin una región objetivo clara o se sospeche que el organismo está fuera del catálogo. Estos casos deben quedar diferenciados en su registro para no confundir **calidad insuficiente**, **múltiples especies** y **fuera de catálogo**. Una imagen sin etiqueta revisada no se convierte automáticamente en un ejemplo de rechazo.

La decisión de representar el rechazo como clase entrenada, regla de calidad, umbral de confianza u otra combinación está **pendiente**. No existe un umbral numérico validado. La calibración y la curva cobertura-riesgo requerirán datos reales y una partición de validación; las pruebas de fuera de catálogo requerirán imágenes pertinentes y autorizadas. La decisión visual no acredita legalidad ni reemplaza al especialista.

## Guion de revisión y acta pendiente

En la reunión real, registrar fecha, participante y su rol con el nivel de detalle autorizado; fuente de los criterios y ejemplos revisados; y acuerdos o desacuerdos sobre:

1. Los nombres científicos o grupos que corresponde asociar a cada nombre comercial y su vínculo con los datos tabulares.
2. Rasgos observables, vistas indispensables, confusiones frecuentes y límites de identificación según calidad y presentación.
3. Tratamiento de imágenes parciales, borrosas, con varios organismos o fuera del catálogo; evidencias mínimas y derivación a revisión humana.
4. Cambios necesarios al catálogo, disponibilidad de fotos autorizadas y responsabilidades para la anotación y doble revisión.

Después de una reunión efectiva, registrar el acta, actualizar el YAML con los acuerdos y la evidencia, y revisar la compatibilidad con el Integrante 1 y el contrato de integración del Integrante 4. Mientras no exista el acta, la tarea permanece parcial y los campos desconocidos se dejan vacíos o pendientes.
