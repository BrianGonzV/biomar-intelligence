# Model card — clasificación visual de recursos hidrobiológicos

**Estado: prototipo académico; no aprobado para uso operativo.** La interfaz
carga `eval/vision/modelo.pt`, el checkpoint histórico local. La evaluación
de ese checkpoint es histórica y usa un split anterior. La experimentación con el dataset y split
actuales está en [entrenamiento.json](../eval/vision/entrenamiento.json) y
[02_experimentacion_vision.ipynb](../notebooks/02_experimentacion_vision.ipynb).
El candidato fine-tuned se conserva en `eval/vision/modelo_transfer_learning.pt`;
no se seleccionó porque quedó por debajo del baseline de embeddings congelados.

## Uso previsto y límites

Prototipo académico para proponer una de cuatro especies en fotografías
seleccionadas, con abstención por umbral y revisión humana. No usar para
fiscalización, cuotas, certificación comercial, decisiones regulatorias ni como
identificación taxonómica definitiva. El umbral es experimental y las etiquetas
no tienen revisión independiente especializada.

## Modelo y datos

- **Referencia experimental actual:** ResNet18 ImageNet congelado como
  extractor de embeddings + regresión logística balanceada. Macro-F1: 0,839 en
  validation y 0,838 en test.
- **Fine-tuning actual:** entrenamiento con pérdida balanceada por frecuencia
  de clase y capas `layer3`/`layer4` descongeladas. Con el mismo preprocesamiento
  de inferencia, Macro-F1: 0,665 en validation y 0,757 en test; no supera la
  referencia y no es el checkpoint de la interfaz. El registro del ciclo de
  entrenamiento obtiene 0,673 en validation con su transformación propia.
- **Datos actuales:** 376 archivos válidos; 345 autorizados para el split:
  207 train, 69 validation y 69 test. Hay fechas GBIF para 357/376 imágenes;
  las fechas representan observaciones, no necesariamente el momento de la
  fotografía. No se inventan las fechas faltantes.
- **Gobernanza:** 372 etiquetas `owner_curated`; cuatro conflictos merluza/jurel
  pendientes. Se excluyeron 11 fotos por licencias/condiciones no admitidas y
  tres duplicados exactos redundantes. El catálogo de especies sigue pendiente
  de revisión especializada; no hay doble anotación ni Kappa.
- **Reproducibilidad:** los binarios de imagen y el checkpoint son locales; un
  clon limpio requiere el paquete de datos de la entrega y los artefactos
  visuales correspondientes.

## Resultados

| Candidato | Validation Macro-F1 | Test Macro-F1 | Test accuracy |
|---|---:|---:|---:|
| Mayoritario | 0,168 | 0,168 | 0,507 |
| Embeddings congelados + logística balanceada | 0,839 | 0,838 | 0,928 |
| ResNet18 fine-tuning balanceado | 0,673 | 0,757 | 0,855 |

El test se utilizó solo para el reporte final. Los intervalos bootstrap y las
métricas por clase están en los artefactos de evaluación. El tamaño reducido y
las etiquetas curadas por el responsable no acreditan desempeño de campo.

## Calibración y rechazo

El umbral de confianza del candidato fine-tuned se seleccionó solo en
validation con riesgo máximo 5 % y cobertura mínima 50 %: τ=0,835, cobertura
53,6 % y riesgo observado 2,7 %. En test aceptó 40/69 (58,0 %) y el riesgo entre
aceptados fue 7,5 %. No hay un conjunto externo `NO_IDENTIFICABLE` evaluado; la
abstención por confianza no demuestra detección OOD ni es una garantía
operacional.

`NO_IDENTIFICABLE` es una salida de rechazo, no una quinta clase de entrenamiento.
La visualización [Grad-CAM](../eval/vision/gradcam_test.json) es una atribución
exploratoria, no prueba de que el modelo atienda rasgos taxonómicos.

## Riesgos y trabajo pendiente

- Revisión especializada y conciliación de etiquetas, en particular jurel y
  merluza; evaluación con doble anotación.
- Casos independientes fuera de catálogo, borrosos, con varias especies y con
  diferentes ángulos/iluminación.
- Galería de errores, revisión de atajos de fondo y evaluación externa.
- Probar la preparación desde el paquete local en un clon limpio y validar el
  procedimiento con otra persona.
- Validar por especialista el catálogo, el umbral y el uso de la abstención.
