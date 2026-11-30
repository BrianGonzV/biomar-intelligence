# Inventario preliminar de fuentes de imágenes

**Estado: parcial, sin imágenes incorporadas al dataset.** Consulta realizada el 29-11-2026 para E1-P2-01. El catálogo de especies y las etiquetas siguen pendientes de validación por especialista. Este documento registra lo que indican las fichas consultadas, no certifica que la identificación sea correcta ni que la licencia sea adecuada para todos los usos previstos.

## Fuentes candidatas

| Fuente | Qué aporta y condiciones verificadas | Decisión antes de usar |
|---|---|---|
| Captura propia en caleta, terminal o mercado | Fotos cercanas a las condiciones del piloto. Todavía no hay campaña ni autorizaciones registradas. | Aplicar el [protocolo](protocolo_captura.md), obtener autorizaciones aplicables y acordar almacenamiento. |
| [iNaturalist: licencias](https://help.inaturalist.org/en/support/solutions/articles/151000175695) | La licencia de las fotos se consulta por foto y puede ser distinta de la licencia de los datos de la observación; puede haber material con derechos reservados. | Comprobar autor, licencia y términos de cada foto; contrastar identificación y registrar observación original. |
| [GBIF: publicación multimedia](https://techdocs.gbif.org/en/data-publishing/multimedia-publishing) | Permite localizar observaciones y medios. Algunas formas de publicación solo enlazan medios sin metadatos individuales de licencia o autor. | Abrir la fuente de cada medio y comprobar derechos y procedencia; una licencia del conjunto de observaciones no basta para confirmar la de la imagen. |
| [Wikimedia Commons: reutilización](https://commons.wikimedia.org/wiki/Commons:Reuse) | Cada archivo tiene ficha con autor, procedencia y condiciones; la propia guía recomienda verificar la información. | Revisar licencia y atribución de cada archivo, restricciones adicionales y pertinencia de la imagen. |
| [FishBase: contribución de fotografías](https://fishbase.se/contribu.htm) | Puede servir para buscar referencias de peces; indica que el copyright de las imágenes aportadas permanece con su titular. No se verificó una licencia general que autorice usar sus fotografías para entrenamiento. | Revisar ficha y permiso específicos o solicitar autorización al titular antes de usar. No asumir que disponibilidad equivale a licencia abierta. |

No se han evaluado cantidades disponibles por especie ni descargado fotos. La presencia en una plataforma no demuestra que una imagen represente las condiciones de Piura o de una captura local.

## Fichas individuales revisadas

Las siguientes fichas son **candidatas para revisión**, no elementos aprobados del dataset. Los taxones citados son los descritos por sus fuentes; la correspondencia con las clases comerciales del proyecto debe confirmar el especialista.

| ID | Ficha y autor indicado | Licencia o estado que declara la ficha | Limitación y decisión |
|---|---|---|---|
| IMG-CAND-001 | [Tentáculos y pico de *Dosidicus gigas*](https://commons.wikimedia.org/w/index.php?title=File:Humbolt_squid_tentacles_and_beak.jpg&oldid=1305178398), ZoologicalLee / Leanne Elder | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): atribución, enlace a licencia e indicación de cambios según la ficha. | Vista parcial tomada en el mar de Cortés; revisar utilidad y etiqueta con especialista. No incorporada. |
| IMG-CAND-002 | [Valva atribuida a *Argopecten purpuratus*](https://commons.wikimedia.org/w/index.php?title=File:Argopecten_purpuratus_(purple_scallop)_1.jpg&oldid=1034226111), James St. John | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/): atribución, enlace a licencia e indicación de cambios según la ficha. | Es una valva, no necesariamente una imagen representativa del producto completo del piloto; localidad no especificada. No incorporada. |
| IMG-CAND-003 | [*Dosidicus gigas* Alaska 1](https://commons.wikimedia.org/w/index.php?title=File:Dosidicus_gigas_Alaska_1.jpg&oldid=1037359932), stevestevens | La ficha identifica [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). | **Retener:** el título y la descripción dicen *Dosidicus gigas*, pero los datos estructurados de la misma ficha indican *Berryteuthis magister*. Exige revisión taxonómica en la observación original y por especialista antes de cualquier uso. No incorporada. |
| IMG-CAND-004 | [*Merluccius gayi*](https://commons.wikimedia.org/wiki/File:Merluccius_gayi.jpg), ilustración atribuida a Paul Louis Oudart, Claudio Gay y Christophe Annedouche | La ficha marca dominio público, con condiciones de jurisdicción y fecha descritas allí. | Es una **ilustración histórica**, no una fotografía de captura. Puede considerarse referencia documental tras verificar procedencia, pero no se propone como foto de entrenamiento. No incorporada. |

Las licencias indicadas corresponden a las fichas consultadas en la fecha anterior. Antes de descargar o utilizar cada archivo, revisar nuevamente la ficha y la fuente original, verificar atribución, permisos y posibles restricciones de privacidad, e identificar si permite el uso académico, redistribución y transformaciones previstas. Las condiciones de entrenamiento y distribución deben revisarse para el caso concreto; no se interpreta una licencia como validación taxonómica.

## Ficha de incorporación por imagen

Cuando se seleccione una imagen, registrar como mínimo: ID local; URL de la ficha y de la imagen original; fuente original y autor; fecha de consulta; licencia exacta y enlace; texto de atribución; permisos adicionales y restricciones; taxón de origen y responsable de su revisión; especie propuesta en el catálogo; descripción visual y calidad; ejemplar/sesión o incertidumbre sobre estos; duplicados conocidos; usos aprobados; modificaciones; y decisión motivada de incluir, retener o excluir. Relacionar este registro con el esquema de metadatos del [protocolo](protocolo_captura.md).

En caso de licencia ausente, procedencia dudosa, identidad conflictiva o autorización insuficiente, retener la imagen hasta resolverlo. El especialista debe revisar las etiquetas; las fotos sin agrupación fiable necesitan una decisión documentada antes de crear particiones. No se deben subir imágenes ni formularios firmados al repositorio antes de acordar el almacenamiento.

## Registro estructurado y resumen

El archivo [inventario_imagenes.json](../data/inventario_imagenes.json) contiene las cuatro fichas anteriores, sin imágenes. Cada entrada conserva el taxón descrito en la fuente, la vista, el estado y las revisiones pendientes. `excluida` se refiere al conjunto fotográfico de entrenamiento y no impide evaluar una ilustración como referencia documental. Para una decisión `aprobada`, el registro exige revisión taxonómica y de derechos verificadas, un código de revisor y un alcance de uso. Esta validación comprueba que se registraron esos datos; no certifica que las revisiones hayan sucedido ni reemplaza su evidencia.

Desde la raíz, ejecutar `python -m src.vision.inventario` con el entorno del proyecto imprime un resumen por estado, taxón de la fuente y vista. Son recuentos de fichas revisadas, **no** estimaciones del total de imágenes disponibles ni del dataset. El campo de taxón conflictivo se conserva como tal y no se reparte entre especies. Al ampliar el registro, documentar los permisos adicionales, atribuciones, duplicados y evidencia de revisión antes de incorporar archivos; el JSON actual no reemplaza un manifiesto completo del dataset.
