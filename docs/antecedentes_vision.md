# Antecedentes de visión para identificación de especies

**Estado: revisión bibliográfica inicial, no comparación experimental.** Relacionada con E1-P2-09 del Plan Maestro v3. Consulta y verificación de DOI: 2026-11-29. Las referencias exportables se encuentran en `docs/antecedentes_vision.bib`.

## Criterio de selección

Se priorizaron artículos de investigación con DOI verificable, acceso abierto indicado por el editor y aplicación explícita de visión por computador a peces. Son antecedentes metodológicos; sus conjuntos de datos, taxones, condiciones de captura y métricas no son equivalentes al futuro piloto BioMar.

| Referencia | Problema y datos del estudio | Aporte útil para BioMar | Límite de transferencia |
|---|---|---|---|
| Robillard et al. (2023), [DOI](https://doi.org/10.1002/ece3.9987) | Fotografías de peces amazónicos de Loreto y de colección; 3 068 imágenes con identificación verificada por ictiólogos. Combina enmascaramiento U-Net y CNN para 33 géneros. | Justifica registrar procedencia, usar revisión experta y documentar por qué una clase taxonómica puede ser más viable que especie. | No es el mismo conjunto de especies, tarea ni protocolo de separación. Su 97,9 % medio para géneros no es una meta ni una métrica de BioMar. |
| Knausgård et al. (2022), [DOI](https://doi.org/10.1007/s10489-020-02154-9) | Detección con YOLO seguida de clasificación CNN-SE en imágenes submarinas templadas; discute ruido, iluminación y hábitat, con transferencia de aprendizaje. | Distingue detección de clasificación y apoya registrar condiciones de luz/calidad. Si el piloto recibe múltiples ejemplares por foto, se debe replantear la tarea antes de entrenar. | BioMar parte de clasificación de imagen completa, no de vídeo submarino ni cajas delimitadoras. Sus resultados no se reutilizan. |
| Yang et al. (2024), [DOI](https://doi.org/10.1002/eng2.12992) | Clasificación marina jerárquica con ViT y etiquetas desde clase hasta especie, más explicación Grad-CAM. | Muestra que la granularidad taxonómica debe declararse y que la explicación visual es una salida posterior a una evaluación válida. | El catálogo vigente de BioMar tiene tres clases provisionales, no una jerarquía validada. No se adopta ViT ni Grad-CAM por esta lectura. |

## Decisiones que informan, no sustituyen, al piloto

1. Las fotos deben conservar metadatos de captura, taxón propuesto y revisión especialista; esto está previsto en `src/vision/metadatos.py`, pero aún no existen registros reales.
2. El alcance v0 se mantiene como clasificación de una imagen completa. Una foto con especies múltiples se marca para rechazo o revisión; pasar a detección/segmentación requiere una decisión, anotaciones geométricas y nuevos artefactos.
3. La selección de modelos y cualquier umbral se realizará solo después de disponer de fotos autorizadas, clases validadas, deduplicación y particiones sin fuga.
4. La evaluación futura debe informar la granularidad taxonómica, el conjunto de test y condiciones de captura. No se fijan metas numéricas a partir de los artículos citados.

## Uso previsto en el informe

Esta matriz respalda el contexto del diseño y las limitaciones de transferir resultados entre dominios. Cuando haya un modelo real, se añadirá una comparación experimental separada con los mismos splits y métricas de BioMar; no se completará esa sección con cifras de terceros.
