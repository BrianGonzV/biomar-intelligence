# Corpus de BioMar Intelligence

Este corpus inicial contiene solo documentos institucionales seleccionados para
el prototipo. El manifest conserva URL permanente, descarga, checksum, especie,
fecha y licencia. Los dos documentos fueron verificados en el repositorio
Digital IMARPE, que registra `rights.uri` CC BY 4.0; atribuir la fuente conforme
a esa licencia. Ninguna norma se etiqueta como vigente a partir de su mera
presencia en el repositorio.

Archivos pesados pertenecen a datos del proyecto, no al código. No se descargan
de nuevo ni se sobrescriben si ya existen. Para refrescar la descarga explícita:
`uv run python -m src.rag.ingestion`. Las fuentes y criterios están en
`docs/inventario_corpus.md`; el PDF de 2018 es una guía de arrastre y su alcance
no representa todas las especies ni todas las condiciones de captura de Piura.
