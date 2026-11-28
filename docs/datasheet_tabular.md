# Datasheet de datos tabulares v0 (E1-P1-07)

Estado: borrador. Completar los campos "—" cuando se descarguen los archivos.

## Motivación
Los datos sirven para pronosticar toneladas desembarcadas por mes (puerto y especie) en
el proyecto BioMar Intelligence, y para mostrarlas en el dashboard y el mapa.

## Composición
Cada fila es un mes de un puerto y una especie. Unidad: toneladas (según la fuente: TMB o t).
Número de filas, puertos, especies y periodo: —

## Diccionario de variables

| Variable | Tipo | Unidad | Descripción |
|----------|------|--------|-------------|
| puerto | texto | — | Puerto o punto de desembarque, en mayúsculas y sin espacios sobrantes |
| especie | texto | — | Nombre común de la especie tal como lo da la fuente |
| anio | entero | — | Año (1990 a 2100 en la validación) |
| mes | entero | — | Mes de 1 a 12 |
| toneladas | decimal | t | Desembarque del mes; no puede ser negativo; puede faltar |
| fuente | texto | — | Entidad y nombre del conjunto de datos |
| fecha_descarga | texto | AAAA-MM-DD | Día en que se bajó el archivo |

## Procedencia y licencia
Ver `docs/inventario_datos_tabulares.md`. La licencia de cada fuente se anota ahí.

## Preprocesamiento
Se limpian espacios, se pasa a mayúsculas, se convierten las toneladas a número (lo que no
es número queda como faltante) y se valida con pandera (`src/data/schemas.py`).

## Criterios de exclusión
—  (por ejemplo: series con menos de 36 meses continuos, que se documentan en la viabilidad).

## Sesgos y límites conocidos
- Los datos de pesca artesanal vienen de reportes de los puntos de desembarque, así que
  pueden tener subregistro.
- Los datos de anuarios en PDF pueden tener errores al pasarlos a tabla.
- Los puertos y especies del piloto pueden no representar a todo el litoral.

## Usos previstos y no previstos
Previsto: pronóstico mensual con incertidumbre y apoyo a decisiones de monitoreo.
No previsto: control, sanción o fiscalización.

## Mantenimiento
Datos versionados con DVC. Responsable: Integrante 1.
