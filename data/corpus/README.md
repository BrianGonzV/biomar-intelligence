# Corpus de BioMar Intelligence

Este corpus inicial contiene tres documentos institucionales seleccionados para
el prototipo: guía de peces, artículo de pota y protocolo de concha de abanico.
El manifest conserva URL permanente, descarga, checksum, especie, fecha,
licencia y estado de aprobación. Las licencias se verificaron individualmente
en las fichas del repositorio Digital IMARPE; atribuir cada fuente conforme a
sus condiciones. Un artículo de jurel se excluyó por conflicto entre la ficha
CC BY 4.0 y el aviso CC BY-NC-ND 3.0 dentro del PDF. Ninguna norma se etiqueta
como vigente a partir de su mera presencia en el repositorio.

Archivos pesados pertenecen a datos del proyecto, no al código. No se descargan
de nuevo ni se sobrescriben si ya existen. Para refrescar la descarga explícita:
`uv run python -m src.rag.ingestion`. Las fuentes y criterios están en
`docs/inventario_corpus.md`; el PDF de 2018 es una guía de arrastre y su alcance
no representa todas las especies ni todas las condiciones de captura de Piura.
