# Calendario de vedas (E1-P1-03)

Calendario parcial del piloto regional, consultado el 28 de noviembre de 2026.

| Especie | Medida | Publicación | Inicio | Fin inclusivo | Ámbito |
|---|---|---|---|---|---|
| Merluza | Veda reproductiva | 2025-02-20 | 2025-02-21 | 2025-03-22 | Extremo norte–04°S y 05°S–06°S. [RM 078-2025-PRODUCE](https://www.gob.pe/institucion/produce/normas-legales/6492869-078-2025-produce) |
| Merluza | Veda reproductiva | 2025-03-06 | 2025-03-07 | 2025-04-05 | 04°S–05°S. [RM 00106-2025-PRODUCE, comunicación oficial](https://www.gob.pe/institucion/produce/noticias/1121513-produce-amplia-veda-de-merluza-para-proteger-su-reproduccion) |
| Pota | Suspensión extractiva | 2025-09-08 | 2025-09-10 | Sin fecha en la ficha de la norma | Nacional. [RD 00162-2025-PRODUCE/DGSFS-PA](https://www.gob.pe/institucion/produce/normas-legales/7133366-00162-2025-produce) |

La concha de abanico queda con estado desconocido en este calendario. Las áreas de
extracción y los puertos de desembarque son entidades distintas. Las reglas locales,
excepciones, reaperturas y autorizaciones requieren verificación específica.

## Uso en el modelo
El cruce lee [vedas.csv](../data/raw/vedas.csv). La bandera vale 1 cuando el mes coincide
con un periodo documentado cuyo inicio ya se había publicado antes del mes objetivo.
Cuando falta el fin se acredita únicamente el mes de inicio. Los demás casos se conservan
como desconocidos. El entrenamiento termina antes de estas normas y la columna quedó
sin observaciones en el ajuste. La figura y el modelo de esta corrida no le atribuyen efecto.

## Medidas verificadas después de congelar la evaluación

Estas medidas amplían el inventario regulatorio. El CSV del modelo publicado conserva
la versión exacta usada para la evaluación reservada. Una evaluación nueva debe definir
primero qué medidas son representativas de cada serie y qué fechas estaban disponibles.

| Recurso | Medida y alcance confirmado | Fuente oficial |
|---|---|---|
| Merluza | RM 279-2022-PRODUCE, ficha del 24/08/2022. Veda de 30 días desde el día posterior a su publicación en El Peruano, del límite marítimo norte a 04°S. La resolución establece excepciones para parte de la flota artesanal. | [Ficha y resolución](https://www.gob.pe/institucion/produce/normas-legales/3371229-279-2022-produce) |
| Merluza | RM 299-2022-PRODUCE, ficha del 09/09/2022. Veda de 30 días desde el día posterior a su publicación en El Peruano, entre 04°S y 05°S. | [Ficha y resolución](https://www.gob.pe/institucion/produce/normas-legales/3459481-299-2022-produce) |
| Pota | RD 00112-2025-PRODUCE/DGSFS-PA. Suspensión extractiva efectiva desde las 00:00 del 30/06/2025, con condiciones para desembarques de embarcaciones con zarpe previo. | [Comunicado de PRODUCE](https://www.gob.pe/institucion/produce/noticias/1201414-produce-dispuso-la-suspension-de-la-captura-de-pota-en-busca-de-la-sostenibilidad-de-su-pesqueria) |
| Moluscos bivalvos, incluida concha de abanico | RD 078-2026-SANIPES/DFS. Cierre sanitario del área de producción Parachique (012-SECH-08) a la extracción y cosecha desde el 24/04/2026. Su alcance se restringe a esa área de producción. | [Resolución de SANIPES](https://www.gob.pe/institucion/sanipes/normas-legales/8082338-078-2026-sanipes-dfs) |
