<<<<<<< HEAD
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
=======
# Datasheet de imágenes BioMar

**Estado:** dataset local auditado y usado en un experimento visual; etiquetas
curadas por el responsable, pendientes de validación taxonómica especializada.
**Versión:** 1.1
**Alcance:** E1-P2-10 del Plan Maestro.
>>>>>>> c0ace0b (etapa 4)

## Resumen

El inventario local contiene 376 fotografías legibles: 192 concha de abanico, 48
merluza, 101 pota y 35 jurel. El usuario confirmó control de calidad y
consentimiento de autores; el registro refleja esas confirmaciones, pero las
pruebas individuales de consentimiento no se publican. El control técnico abre
los 376 archivos y verifica formato, dimensiones y hashes; no prueba exactitud
taxonómica ni representatividad de campo.

Para el experimento se admitieron 358 fotografías bajo la política provisional:
186 concha de abanico, 46 merluza, 97 pota y 29 jurel. Se excluyeron 11 por
licencias/condiciones no admitidas, cuatro por conflicto merluza/jurel y tres
duplicados exactos redundantes. Las 372 etiquetas no conflictivas están marcadas
`owner_curated`; no equivalen a revisión independiente ni doble anotación.

El split por grupos es 214 train, 72 validation y 72 test. El modelo elegido por
validation obtuvo macro-F1 0,823 en validation y 0,824 en test. Este resultado es
experimental: el catálogo aún espera aprobación de especialista, el test de
jurel contiene cinco imágenes y no existen metadatos de condiciones útiles para
medir ángulo/iluminación. No es autorización para uso operativo.

Los binarios están en el entorno local y Git los ignora; no se incluyen en un
clon. No hay remote DVC configurado. El inventario fuente es
`data/raw/images/metadata.csv`. Conteos y archivos de auditoría se conservan en
`eval/vision/resumen_dataset.json` y `eval/vision/auditoria_imagenes.csv`;
procedencia resumida en `docs/inventario_imagenes.md`.

## Uso previsto y clases

El experimento evalúa clasificación visual limitada de cuatro especies
comerciales, con abstención cuando la entrada es incierta o ajena al catálogo.
Uso académico y de demostración únicamente; no determina taxonomía,
fiscalización, decisiones comerciales ni autorización de captura.

| Clase propuesta | Nombre científico propuesto | Inventario | Elegibles | Estado |
|---|---|---:|---:|---|
| Concha de abanico | *Argopecten purpuratus* | 192 | 186 | Curada por responsable; revisión especialista pendiente |
| Merluza | *Merluccius gayi* | 48 | 46 | Curada por responsable; equivalencia taxonómica pendiente |
| Pota | *Dosidicus gigas* | 101 | 97 | Curada por responsable; revisión especialista pendiente |
| Jurel | *Trachurus murphyi* | 35 | 29 | Curada por responsable; revisión especialista pendiente |

`NO_IDENTIFICABLE` es una salida de abstención, no una quinta clase de
entrenamiento. El umbral del prototipo se calibró con validation; no ha sido
validado por un especialista ni como criterio operativo.

## Procedencia, consentimiento y licencias

Los metadatos proceden de archivos Darwin Core/iNaturalist y relacionan cada foto
con su URL, licencia declarada e identificador de registro. El usuario confirmó
consentimiento y control de calidad. La confirmación no valida especie ni
convierte una licencia restrictiva en permiso para cualquier uso.

La distribución declarada en `metadata.csv` es:

| Licencia/estado declarado | Imágenes |
|---|---:|
| CC BY-NC 4.0 | 333 |
| CC BY 4.0 | 20 |
| CC0 1.0 | 12 |
| CC BY-NC-SA 4.0 | 5 |
| CC BY-NC-ND 4.0 | 1 |
| “Usage Conditions Apply” | 2 |
| Desconocida | 3 |

La política experimental admite CC0, CC BY y CC BY-NC, no licencia ausente ni
condiciones no especificadas. La inclusión en un experimento local no constituye
resolución legal sobre redistribución, uso comercial o publicación de imágenes.
La procedencia y el alcance de uso deben confirmarse por ficha antes de
compartir imágenes o desplegar el modelo.

No se incluyen en Git los binarios, formularios firmados, claves que identifiquen
autores ni coordenadas precisas. El consentimiento y la procedencia deben
conservarse en almacenamiento restringido aprobado por el equipo.

## Calidad, transformación y duplicados

El usuario confirmó la revisión de calidad. La auditoría técnica verifica
lectura, formato, dimensiones, límite de píxeles y hashes; no evalúa si la
etiqueta taxonómica es correcta. Tres imágenes superaban el límite de 40
millones de píxeles. Se crearon derivados de 39 millones de píxeles con
orientación EXIF aplicada y EXIF eliminado; los originales se conservaron. El
manifiesto está en `eval/vision/imagenes_redimensionadas.json`.

La auditoría identificó siete pares visuales candidatos: cinco pares con
SHA-256 idéntico y dos pares cercanos por hash perceptual. Tres duplicados
exactos del mismo taxón fueron excluidos como redundantes; los pares con posible
conflicto merluza/jurel se retuvieron fuera del experimento hasta revisión. No
se borraron archivos.

Los identificadores `dwc-<id>` funcionan como grupos conservadores de registro;
no prueban por sí mismos que las fotos correspondan al mismo ejemplar o sesión.
El split agrupa ejemplar/sesión y candidatos visuales para reducir fuga.

## Anotación, particiones y evaluación

<<<<<<< HEAD
La versión siguiente se publicará solo después de acordar almacenamiento, recibir imágenes autorizadas y completar la revisión mínima de metadatos. Debe conservar esta v0 para que la ausencia inicial de datos permanezca trazable.
>>>>>>> b33877a (definir métricas y riesgos de clasificación)
=======
De 376 filas, 372 etiquetas no conflictivas fueron curadas por el responsable
(`owner_curated`); cuatro filas merluza/jurel permanecen pendientes. No se
realizaron dos rondas independientes, conciliación con especialista ni cálculo
de Cohen's Kappa. El split agrupado contiene 214/72/72 imágenes en
train/validation/test.

El modelo seleccionado fue ResNet18 con embeddings ImageNet congelados y
regresión logística balanceada. En validation, macro-F1 fue 0,823 frente a
0,580 del candidato transfer learning y 0,173 del baseline mayoritario. En test,
el seleccionado obtuvo accuracy 0,917, macro-F1 0,824 y ECE 0,080. Recall por
clase: concha 0,973, jurel 0,600 (3/5), merluza 0,700 y pota 1,000. El conjunto
pequeño, especialmente jurel, impide inferir desempeño de campo.

Temperature Scaling en validation obtuvo T=1,3821. El usuario eligió para el
prototipo un máximo de riesgo observado de 5 % y cobertura mínima de 50 %;
validation seleccionó τ=0,7226. Con ese umbral, validation aceptó 62/72 casos
(riesgo 3/62 = 4,8 %) y test aceptó 59/72 (sin errores aceptados). El tamaño de
muestra no permite tratar 0 errores observados como riesgo cero garantizado. La
abstención no demuestra detección OOD.

## Limitaciones y condiciones para avanzar

- Obtener revisión taxonómica especializada, en particular para las etiquetas
  jurel/merluza, y conservar evidencia de la adjudicación.
- Evaluar con más ejemplares independientes, condiciones representativas y
  ejemplos fuera del catálogo; completar evaluación por subgrupos.
- Crear una galería de errores segura y revisar atribuciones Grad-CAM sin
  tratarlas como explicación causal.
- Configurar remote DVC y comprobar que un clon limpio recupera imágenes y
  checkpoint con hashes reproducibles.
- Mantener umbral y modelo como experimentales hasta completar validación
  especialista, escenarios integrales y aprobación de uso.

Los archivos de auditoría se generan con `uv run python -m src.vision.prepare`
(implementado en `src/vision/prepare.py`).
>>>>>>> c0ace0b (etapa 4)
