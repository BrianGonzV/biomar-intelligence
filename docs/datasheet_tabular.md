# Datasheet de datos tabulares v0 (E1-P1-07)

Estado: borrador. Completar los campos "—" cuando se descarguen los archivos.

## Motivación
Los datos sirven para pronosticar toneladas desembarcadas por mes (puerto y especie) en
el proyecto BioMar Intelligence, y para mostrarlas en el dashboard y el mapa.

## Composición
Cada fila es un mes de un puerto y una especie. Unidad: toneladas (según la fuente: TMB o t).
Fuente principal revisada: DIREPRO Piura (corte 07-2026). 4 703 filas, 15 puntos de desembarque de Piura (10 públicos y 5 privados anónimos), 169 especies, de enero de 2022 a julio de 2026 (55 meses). 50 filas no tienen especie ni volumen (puntos sin registro ese mes, se guardan aparte) y 1 fila con especie tiene el volumen vacío.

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
| provincia, distrito, ubigeo | texto | — | Ubicación del punto de desembarque (extras de la fuente de Piura) |
| tipo_puerto | texto | — | Público o privado |

## Procedencia y licencia
Ver `docs/inventario_datos_tabulares.md`. La licencia de cada fuente se anota ahí.

## Preprocesamiento
Se corrigen las filas con coma de miles (por ejemplo 3,027.378), se saca año y mes de `FECHA_CORTE`, se limpian espacios, se pasa a mayúsculas (así se unen nombres como "Tiburon azul" y "Tiburon Azul"), se convierten las toneladas a número (lo que no es número queda como faltante) y se valida con pandera (`src/data/schemas.py`).

## Criterios de exclusión
Series con menos de 36 meses seguidos (ver `docs/informe_viabilidad.md`). Un mes sin fila no se rellena con cero.

## Sesgos y límites conocidos
- La fuente principal solo cubre Piura; no representa a La Libertad ni a Áncash.
- Los datos vienen de reportes de los puntos de desembarque y pueden tener subregistro; no se sabe si un mes ausente es "sin pesca" o "sin registro".
- Los datos de anuarios en PDF pueden tener errores al pasarlos a tabla.
- Los puertos y especies del piloto pueden no representar a todo el litoral.

## Usos previstos y no previstos
Previsto: pronóstico mensual con incertidumbre y apoyo a decisiones de monitoreo.
No previsto: control, sanción o fiscalización.

## Mantenimiento
Datos versionados con DVC. Responsable: Integrante 1.
