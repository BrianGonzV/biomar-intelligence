# Inventario de fuentes de imágenes

<<<<<<< HEAD
**Actualizado:** 2026-12-01. Este documento separa las imágenes locales del
dataset de las fuentes externas candidatas; no presenta las candidatas externas
como imágenes descargadas o incorporadas.
=======
**Estado: experimento visual local ejecutado; etiquetas pendientes de validación especializada.** `data/raw/images/metadata.csv` registra 376 archivos presentes: 192 concha de abanico, 48 merluza, 101 pota y 35 jurel. La auditoría abre los 376. El usuario confirmó control de calidad y consentimiento de autores; esas confirmaciones constan en las filas, pero no se publican pruebas individuales. La calidad visual y el consentimiento no verifican la etiqueta taxonómica. Hay 372 etiquetas `owner_curated` y cuatro conflictos merluza/jurel pendientes; no hubo doble anotación ni revisión especializada. Once registros se excluyeron por licencia/condiciones no admitidas y tres duplicados exactos del mismo taxón por redundancia; el experimento incluyó 358 fotos. Se detectaron siete pares candidatos (cinco exactos por SHA-256); los pares conflictivos quedaron excluidos y no se borró ninguna imagen. Tres derivados reducidos están registrados en `eval/vision/imagenes_redimensionadas.json`; los originales se conservaron. Los binarios están localmente, ignorados por Git, sin remoto DVC configurado.

Las licencias declaradas son: 333 CC BY-NC 4.0, 20 CC BY 4.0, 12 CC0 1.0, 5 CC BY-NC-SA 4.0, 1 CC BY-NC-ND 4.0, 2 “Usage Conditions Apply” y 3 desconocidas. La política provisional admite CC BY-NC, CC BY y CC0; excluye los 11 casos con condiciones no admitidas o desconocidas. En las 35 filas de JUREL figuran 31 CC BY-NC 4.0, 2 CC BY-NC-SA 4.0 y 2 “Usage Conditions Apply”; revisar cada ficha antes de considerar la afirmación general de código abierto como autorización para redistribuir o desplegar.
>>>>>>> c0ace0b (etapa 4)

## Dataset local

La inspección de `data/raw/images/` encontró 379 archivos de imagen:

| Ubicación/clase | Archivos |
|---|---:|
| `darwin_core_archive/concha_de_abanico` | 192 |
| `darwin_core_archive/merluccius_gayi` | 48 |
| `darwin_core_archive/pota` | 101 |
| `darwin_core_archive/trachurus_murphyi` | 35 |
| `reducidas/darwin_core_archive/concha_de_abanico` | 3 |
| **Total en disco** | **379** |

Los 3 archivos de `reducidas/` son derivados y no deben contarse como
ejemplares independientes. Estas cifras cuentan archivos, no imágenes únicas:
la deduplicación y la agrupación por ejemplar/sesión deben verificarse antes de
crear particiones.

El usuario confirmó que las imágenes locales están autorizadas y pasaron su
control de calidad. La confirmación no completa por sí sola el registro
individual de procedencia: al 2026-12-01, `data/raw/images/metadata.csv`
contiene solo la cabecera. `metadata_template.csv` tiene 379 filas autogeneradas
con campos por completar, incluidos `source`, `license`, `consent_status`,
`capture_date` y los IDs de ejemplar/sesión. No usar esos valores pendientes
como metadatos verificados ni como prueba de falta de autorización.

La fuente local corresponde al archivo Darwin Core organizado por clase. Para
cada imagen, completar el inventario según el esquema de
[`metadata_template.csv`](../data/raw/images/metadata_template.csv) y el
[`protocolo de captura`](protocolo_captura.md). Registrar origen y licencia
exactos; si la imagen es de terceros, añadir URL del medio y de su ficha,
autoría, atribución, fecha de consulta y permisos de entrenamiento y
redistribución. No incluir consentimientos firmados ni datos personales en el
repositorio.

## Fuentes externas candidatas

Estas plataformas permiten localizar material, pero la presencia de una imagen
no acredita su licencia, pertinencia para las condiciones de Piura ni
identificación taxonómica.

| Fuente | Verificación necesaria antes de usar |
|---|---|
| Captura propia | Revisar el [formato de consentimiento](formato_consentimiento_imagenes.md), permisos del lugar y titularidad del ejemplar. Registrar por separado cada permiso y sus usos. |
| [iNaturalist](https://www.inaturalist.org/) ([uso de fotos](https://help.inaturalist.org/en/support/solutions/articles/151000169918), [términos](https://www.inaturalist.org/pages/terms)) | Comprobar licencia, autor y ficha de cada foto; la licencia de una observación no debe asumirse como permiso de redistribución de su imagen. |
| [GBIF](https://www.gbif.org/) ([uso de datos](https://www.gbif.org/terms/data-user), [medios](https://techdocs.gbif.org/en/data-publishing/multimedia-publishing)) | Abrir la fuente original de cada medio y comprobar su licencia y atribución; no inferir los derechos de la imagen a partir de la licencia de un registro agregado. |
| [Wikimedia Commons](https://commons.wikimedia.org/wiki/Commons:Reuse) | Revisar la ficha del archivo, autor, licencia, atribución y restricciones de cada imagen. |
| [FishBase](https://www.fishbase.se/search.php) ([fotografías](https://fishbase.se/contribu.htm)) | Verificar los derechos indicados por el titular en cada foto. La disponibilidad en el portal no concede una licencia general para entrenamiento o redistribución. |

## Candidatas documentadas, no incorporadas

Las siguientes fichas se anotaron en la versión consultada el 2026-11-29. No
son parte del conteo del dataset local. Revisar de nuevo la ficha y la fuente
original antes de descargar o usar; las licencias y atribuciones se registran
como declaraciones de esas fichas, no como una validación independiente actual.

| ID | Ficha y licencia declarada | Limitación / decisión |
|---|---|---|
| IMG-CAND-001 | [Tentáculos y pico de *Dosidicus gigas*](https://commons.wikimedia.org/w/index.php?title=File:Humbolt_squid_tentacles_and_beak.jpg&oldid=1305178398), atribuida a ZoologicalLee / Leanne Elder; CC BY 4.0 según la ficha. | Vista parcial y de otra localidad; revisar pertinencia con especialista. No incorporada. |
| IMG-CAND-002 | [Valva atribuida a *Argopecten purpuratus*](https://commons.wikimedia.org/w/index.php?title=File:Argopecten_purpuratus_(purple_scallop)_1.jpg&oldid=1034226111), James St. John; CC BY 2.0 según la ficha. | Es una valva y no necesariamente representa el ejemplar completo; localidad no especificada. No incorporada. |
| IMG-CAND-003 | [*Dosidicus gigas* Alaska 1](https://commons.wikimedia.org/w/index.php?title=File:Dosidicus_gigas_Alaska_1.jpg&oldid=1037359932), atribuida a stevestevens; la ficha declara CC0 1.0. | **Retener:** el título/descripción y los datos estructurados discrepan sobre el taxón. Verificar la fuente y obtener revisión especialista antes de cualquier uso. No incorporada. |
| IMG-CAND-004 | [*Merluccius gayi*](https://commons.wikimedia.org/wiki/File:Merluccius_gayi.jpg), ilustración histórica atribuida en la ficha a Paul Louis Oudart, Claudio Gay y Christophe Annedouche. | La ficha la marca como dominio público bajo sus condiciones; es ilustración, no fotografía de captura. No propuesta para entrenamiento. |

<<<<<<< HEAD
Para cualquier candidata, registrar fuente, titular, licencia exacta, atribución
requerida, transformaciones permitidas y decisión motivada de inclusión,
retención o exclusión. Las licencias `NC` restringen el uso comercial y las
`ND` pueden limitar la distribución de derivados; revisar su compatibilidad con
el uso previsto. Ante licencia ausente, procedencia dudosa o identidad
conflictiva, retener la imagen hasta resolverlo.
=======
El dataset local proviene de archivos Darwin Core/iNaturalist; los conteos de arriba son fotos presentes, no ejemplares únicos ni una muestra representativa de condiciones de Piura. La presencia en una plataforma no demuestra por sí sola la identidad de especie ni el permiso para entrenar.
>>>>>>> c0ace0b (etapa 4)

## Antecedentes metodológicos

Estas publicaciones orientan la metodología; no son evidencia del rendimiento
del dataset ni del modelo BioMar.

1. Villon, S. et al. (2018). *A deep learning method for accurate and fast
   identification of coral reef fishes in underwater images*. Ecological
   Informatics, 48, 238–244. [DOI 10.1016/j.ecoinf.2018.09.007](https://doi.org/10.1016/j.ecoinf.2018.09.007).
   Su entorno submarino no equivale a ejemplares fotografiados en desembarcaderos.
2. Salman, A. et al. (2016). *Fish species classification in unconstrained
   underwater environments based on deep learning*. Limnology and Oceanography:
   Methods, 14(9), 570–585. [DOI 10.1002/lom3.10113](https://doi.org/10.1002/lom3.10113).
   Sus resultados corresponden a sus propios benchmarks y no se extrapolan a BioMar.

## Registro estructurado y resumen

El archivo [inventario_imagenes.json](../data/inventario_imagenes.json) contiene las cuatro fichas anteriores, sin imágenes. Cada entrada conserva el taxón descrito en la fuente, la vista, el estado y las revisiones pendientes. `excluida` se refiere al conjunto fotográfico de entrenamiento y no impide evaluar una ilustración como referencia documental. Para una decisión `aprobada`, el registro exige revisión taxonómica y de derechos verificadas, un código de revisor y un alcance de uso. Esta validación comprueba que se registraron esos datos; no certifica que las revisiones hayan sucedido ni reemplaza su evidencia.

Desde la raíz, ejecutar `python -m src.vision.inventario` con el entorno del proyecto imprime un resumen por estado, taxón de la fuente y vista. Son recuentos de fichas candidatas, **no** estimaciones del total de imágenes disponibles ni del dataset local. El campo de taxón conflictivo se conserva como tal y no se reparte entre especies. Para el dataset incorporado, consultar `data/raw/images/metadata.csv` y los artefactos generados por `uv run python -m src.vision.prepare`; mantener atribuciones y evidencia de revisión asociadas al uso. La selección de 358 imágenes ya se utilizó en un experimento, pero las etiquetas no se consideran validadas para un despliegue.
