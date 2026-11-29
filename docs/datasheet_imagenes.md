<<<<<<< HEAD
# Datasheet del dataset de imágenes

**Estado: dataset no disponible todavía.** Al 30 de noviembre de 2026, `data/raw/images/metadata.csv` solo contiene encabezados y no hay archivos fotográficos de visión en el repositorio. No se reportan resultados de clases, balance, ángulo o luz porque no hay registros que resumir.

## Motivación y usos

Dataset previsto para prototipar clasificación visual de las clases candidatas listadas en `configs/vision_clases.yaml`. No está disponible para identificar especies de manera operativa, fiscalizar o tomar decisiones de pesca.

## Procedencia, licencia y consentimiento

La tabla de metadatos exige fuente, licencia y estado de consentimiento por archivo. No se han descargado ni incluido imágenes de iNaturalist, GBIF, Wikimedia Commons o FishBase. Las condiciones cambian por registro: verificar cada imagen antes de entrenar, generar derivados o redistribuirla. Las fotos propias requerirán consentimiento/autorización registrados; documentos firmados no deben versionarse públicamente.

## Conteos que deben actualizarse

| Dimensión | Conteo actual | Estado |
|---|---:|---|
| Imágenes inventariadas en metadata.csv | 0 | Solo cabecera |
| Archivos autorizados para entrenamiento | 0 | No disponible |
| Etiquetas adjudicadas por especialista | 0 | No disponible |
| Distribución por especie | No calculable | Sin dataset |
| Distribución por ángulo | No calculable | Sin dataset |
| Distribución por iluminación | No calculable | Sin dataset |
| Duplicados auditados | No calculable | Sin archivos |
| Consentimientos | No disponibles | No se afirma consentimiento |

## Esquema y preprocesamiento

El esquema de `data/raw/images/metadata.csv` está definido por `src/vision/schemas.py`: identificador, ruta relativa, etiqueta, IDs de ejemplar/sesión, ángulo, iluminación, procedencia, licencia, consentimiento, fecha y calidad. `src/vision/dataset.py` verifica extensión/decodificación/tamaño, genera SHA-256 y pHash, y produce candidatos de duplicado para revisión humana. No elimina ni altera automáticamente archivos.

## Sesgos y limitaciones por resolver

- No se conoce cobertura de especies, ejemplares, sesiones, procedencias, cámaras o condiciones de mercado.
- Los candidatos taxonómicos no han sido aprobados por especialista; una etiqueta de una plataforma ciudadana no equivale a una verdad de referencia.
- Fotografías repetidas, fondos, bandejas, hielo, iluminación o procedencia pueden causar fuga o atajos visuales. Los splits deben aislar ejemplar y sesión.
- La clase `NO_IDENTIFICABLE` y el rechazo de clases fuera del catálogo necesitan definición, ejemplos reales y evaluación por humanos.
- No se ha verificado compatibilidad de derechos/licencias para entrenamiento de modelos y redistribución de derivados.
- No hay evaluación, calibración ni modelo visual entrenado.

## Mantenimiento

Al ingresar datos, actualizar conteos desde metadata/archivos, registrar las decisiones de anotación y congelar un split agrupado. Conservar fuentes, hashes, licencias y cambios de esquema. No reemplazar este estado por métricas hasta que existan los archivos y la auditoría correspondiente.
=======
# Datasheet de imágenes BioMar v0

**Versión:** 0 (plantilla con estado observado al 2026-11-29)  
**Responsable propuesto:** Integrante 2  
**Alcance:** E1-P2-10 del Plan Maestro v3

Este documento no describe un dataset entrenable todavía. El repositorio no contiene fotografías, `metadata.csv`, anotaciones, particiones ni resultados de un modelo de visión. Las cifras o campos marcados como pendientes no deben convertirse en cero, estimaciones ni afirmaciones de cobertura.

## Motivación y uso previsto

El propósito futuro es evaluar si fotografías autorizadas de recursos hidrobiológicos permiten una clasificación visual limitada, con rechazo de entradas no identificables. El uso previsto es investigación y demostración académica bajo las autorizaciones, licencias y revisiones aplicables; no autoriza identificación taxonómica definitiva, fiscalización, decisiones comerciales o uso fuera del alcance documentado.

La v0 conserva el diseño para que la versión con datos reales pueda explicar su procedencia, preparación, límites y riesgos. Las clases `pota`, `concha_de_abanico` y `merluza` siguen siendo candidatas de un catálogo pendiente de especialista, no categorías visuales validadas.

## Composición y procedencia actual

| Elemento | Estado verificable al cierre de v0 |
|---|---|
| Imágenes incluidas | Ninguna. `data/raw/images/` se ignora para prevenir cargas accidentales. |
| Filas reales de metadatos | Ninguna. El contrato está en `src/vision/metadatos.py`; sus pruebas usan fixtures sintéticos. |
| Fichas de fuente candidatas | Cuatro en `data/inventario_imagenes.json`; no son archivos de imagen ni elementos aprobados del dataset. |
| Etiquetas y anotaciones | Ninguna. Hay catálogo, guía y XML de Label Studio en borrador, pero no proyecto ni rondas reales. |
| Particiones | Ninguna. `data/plantillas/vision_split.csv` solo define el formato de la futura salida. |

Las fuentes candidatas, su licencia declarada y sus restricciones están en `docs/inventario_imagenes.md`. Antes de incorporar cualquier imagen se debe verificar de nuevo autoría, licencia, condiciones de transformación y redistribución, procedencia e identificación. Una ficha visible o una licencia del registro de observación no equivalen por sí mismas a autorización para entrenar o redistribuir una fotografía.

## Recolección, consentimiento y privacidad

La captura propia deberá seguir `docs/protocolo_captura.md` y el formato pendiente de revisión en `docs/formato_consentimiento_imagenes.md`. Las autorizaciones firmadas, claves que vinculen códigos con personas, originales con datos sensibles y coordenadas precisas no pertenecen al repositorio.

Cada fila compartible requiere códigos de imagen, sesión y ejemplar; fecha, condiciones visuales, origen, revisión EXIF y estado de uso. El contrato rechaza una aprobación cuando hay datos sensibles o no se verificó etiqueta/EXIF. Esto valida lo declarado en una fila, pero no sustituye revisión humana, consentimiento ni licencia real.

## Preparación, calidad y exclusiones

El flujo planeado conserva primero el original autorizado en almacenamiento restringido, revisa EXIF/contenido sensible y produce una copia depurada solo cuando corresponda. `src/vision/dedup.py` identifica archivos ilegibles, duplicados exactos y candidatos perceptuales; no borra archivos ni decide exclusiones automáticamente. Las decisiones reales deben conservar motivo, fecha y responsable codificado.

El dataset de entrenamiento futuro excluirá imágenes no autorizadas, sensibles, corruptas o no aprobadas tras revisión. Una imagen difícil no se descarta automáticamente: puede registrarse para revisión o como `no_identificable`, según el criterio que valide el especialista. No hay todavía conteos de exclusión, distribución de luz/ángulo ni tasa de duplicados.

## Etiquetado, particiones y evaluación

La interfaz propuesta está en `configs/label_studio_vision.xml` y la guía en `docs/guia_anotacion_vision.md`. Dos anotadores deben trabajar de forma independiente antes de conciliar; `src/vision/acuerdo.py` calcula κ de Cohen cuando existan rondas reales. No hay κ ni umbral de aceptación en esta versión.

`src/vision/splits.py` asigna componentes conectados de `ejemplar_id` y `sesion_id` a un solo split y rechaza fugas. Su proporción 70/15/15 es un objetivo de planificación, no una distribución real ni una garantía de balance por clase. El test se reservará hasta que se fijen fotos, deduplicación y particiones reales.

## Riesgos, sesgos y limitaciones conocidas

- El catálogo, rasgos distintivos y criterio de rechazo todavía requieren validación de especialista.
- Las fotos de fuente abierta pueden no representar condiciones de Piura, un desembarque o una presentación comercial real.
- Fondo, iluminación, cámara, mercado o sesión pueden correlacionarse con la clase y causar atajos visuales.
- Pocos ejemplares, vistas repetidas o fotos relacionadas pueden inflar métricas si se produce fuga entre splits.
- El reconocimiento visual puede confundir especies similares, organismos parciales, múltiples especies y ejemplares fuera del catálogo.
- No hay evidencia para declarar desempeño, generalización, calibración, seguridad o aptitud operativa.

## Mantenimiento y versión siguiente

Al incorporar datos reales, actualizar esta ficha con: número de imágenes y ejemplares; fechas y alcance geográfico autorizado; distribución por clase, ángulo, luz, origen y estado; licencias; exclusiones; salida de deduplicación; versión del catálogo/interfaz; definición del split; κ y discrepancias; y limitaciones observadas. Los números deben generarse desde metadatos validados y artefactos versionados, no editarse manualmente.

La versión siguiente se publicará solo después de acordar almacenamiento, recibir imágenes autorizadas y completar la revisión mínima de metadatos. Debe conservar esta v0 para que la ausencia inicial de datos permanezca trazable.
>>>>>>> b33877a (definir métricas y riesgos de clasificación)
