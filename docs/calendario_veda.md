# Calendario de vedas (E1-P1-03)

Estado: **pendiente**. No se escribió ninguna fecha porque todavía no están definidas las
especies del piloto, y las fechas solo se aceptan si salen de un documento oficial abierto.

## Cómo completarlo
1. Cuando se cierren las especies (reunión con el especialista), buscar para cada una la
   resolución ministerial de PRODUCE que fija la veda o la temporada de pesca (diario
   oficial El Peruano o el sitio de PRODUCE en gob.pe).
2. Abrir el documento, copiar solo lo que dice y anotar la fecha en que se consultó.

| Especie | Tipo (veda reproductiva / temporada / cuota) | Inicio | Fin | Norma (número y fecha) | URL | Fecha de consulta |
|---------|----------------------------------------------|--------|-----|------------------------|-----|-------------------|
|         |                                              |        |     |                        |     |                   |

## Uso en el modelo
Se usará como variable exógena `bandera_veda` (1 si el mes tiene días de veda). Se
construye en la Etapa 2 a partir de esta tabla.
