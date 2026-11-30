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
