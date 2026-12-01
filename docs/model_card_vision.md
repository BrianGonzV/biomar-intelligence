# Model card — clasificación visual de recursos hidrobiológicos

**Estado: prototipo entrenado; no aprobado para uso operativo.** Checkpoint
seleccionado: `eval/vision/modelo.pt`, versionado con
[DVC](../eval/vision/modelo.pt.dvc). La selección se hizo por validation; los
artefactos y métricas están en [entrenamiento.json](../eval/vision/entrenamiento.json)
y [resultados.json](../eval/vision/resultados.json).

## Uso previsto y límites

Prototipo académico para proponer una de cuatro especies en fotografías
seleccionadas, con abstención por umbral y revisión humana. No usar para
fiscalización, cuotas, certificación comercial, decisiones regulatorias ni como
identificación taxonómica definitiva. El umbral es experimental y las etiquetas
no tienen revisión independiente especializada.

## Modelo y datos

- **Modelo seleccionado:** ResNet18 ImageNet congelado como extractor de
  embeddings + regresión logística balanceada.
- **Comparación:** baseline mayoritario y transfer learning ResNet18 de dos
  fases. El modelo congelado obtuvo mejor macro-F1 en validation (0,823 frente a
  0,580 del transfer learning y 0,173 del mayoritario).
- **Datos:** 376 archivos legibles; 358 incluidos en el experimento: 186 concha
  de abanico, 97 pota, 46 merluza y 29 jurel. Split por grupos: 214 train,
  72 validation, 72 test.
- **Gobernanza:** 372 etiquetas `owner_curated`; cuatro conflictos merluza/jurel
  pendientes. Se excluyeron 11 fotos por licencias/condiciones no admitidas y
  tres duplicados exactos redundantes. El catálogo de especies sigue pendiente
  de revisión especializada; no hay doble anotación ni Kappa.
- **Reproducibilidad:** los binarios de imagen son locales. No hay remote DVC;
  otro clon no puede recuperar imágenes ni checkpoint solo con el puntero.

## Resultados

| Métrica | Validation | Test |
|---|---:|---:|
| n | 72 | 72 |
| Macro-F1 | 0,823 | 0,824 |
| Accuracy | 0,903 | 0,917 |
| ECE (10 bins) | — | 0,080 |
| Recall concha de abanico | — | 0,973 |
| Recall jurel | — | 0,600 (3/5) |
| Recall merluza | — | 0,700 |
| Recall pota | — | 1,000 |

El IC bootstrap 95 % agrupado por grupo es amplio y está registrado en el JSON.
El test tiene solo cinco jureles; las métricas por clase no acreditan desempeño
de campo.

## Calibración y rechazo

Temperature Scaling se ajustó en validation: T=1,3821. El usuario eligió para el
prototipo un máximo de riesgo observado de 5 % y cobertura mínima de 50 %;
validation seleccionó τ=0,7226 (62/72 aceptadas, 3 errores; riesgo 4,8 %). En test
el umbral aceptó 59/72 casos (81,9 %) y no tuvo errores entre los aceptados.
Muestra pequeña; no es una garantía ni una autorización operacional. La
abstención por confianza tampoco demuestra detección OOD.

`NO_IDENTIFICABLE` es una salida de rechazo, no una quinta clase de entrenamiento.
La visualización [Grad-CAM](../eval/vision/gradcam_test.json) es una atribución
exploratoria, no prueba de que el modelo atienda rasgos taxonómicos.

## Riesgos y trabajo pendiente

- Revisión especializada y conciliación de etiquetas, en particular jurel y
  merluza; evaluación con doble anotación.
- Casos independientes fuera de catálogo, borrosos, con varias especies y con
  diferentes ángulos/iluminación.
- Galería de errores, revisión de atajos de fondo y evaluación externa.
- Remote DVC reproducible y prueba por una persona en un clon limpio.
- Validar por especialista el catálogo, el umbral y el uso de la abstención.
