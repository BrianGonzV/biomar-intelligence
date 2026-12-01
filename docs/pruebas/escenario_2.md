# Escenario 2 · Puerto y mes (E4-P1-02)

**Entradas:** DPA Paita, pota, octubre de 2025. Se ejecutó localmente contra el
corte DIREPRO de julio de 2026 en modo retrospectivo, usando observaciones
anteriores al objetivo.

| Nodo | Salida observada |
|---|---|
| Pronóstico | RF estima 7.815,94 TMB para Piura. El baseline regional y el promedio histórico regional del mes son 1.977,50 TMB. |
| Monitoreo | El promedio de octubre para DPA Paita es 252,71 TMB en tres años previos. El informe de octubre de 2024 registra 4,70 TMB en ese puerto. |
| Recuperación | La ficha RD 00162-2025-PRODUCE/DGSFS-PA documenta una suspensión extractiva de pota desde el 10 de septiembre de 2025; no confirma el estado regulatorio de octubre. |
| Síntesis | Intervalos de 80 % [500,43, 10.453,01] TMB y 90 % [48,28, 10.453,01] TMB. Se activó revisión humana por el ancho del intervalo. |

El test independiente registró 25.469,91 TMB regionales; el valor quedó fuera de
ambas bandas. La mejora frente al baseline no se demostró y no debe presentarse
como victoria.

[Traza JSON](../../eval/escenario_2.json) · [Casos de prueba](../../eval/agente_tareas_ml.csv) ·
[Fuente PRODUCE](https://www.gob.pe/institucion/produce/normas-legales/7133366-00162-2025-produce-dgsfs-pa)

<<<<<<< HEAD
![Ejecución en el navegador](escenario_2.png)

## Verificación interactiva adicional

**Fecha:** 2026-12-01. **Estado:** ejecutado en la app local; pendiente de
revisión humana. Esta ejecución consulta octubre de 2025; no sustituye la
observación histórica de octubre de 2024 descrita arriba.

**Entradas:** Pota, `2025-10`, DPA Paita; pregunta opcional “Ficha biológica de
la pota”.

| Nodo | Salida observada |
|---|---|
| Pronóstico | RF, Piura regional: `7.815,94 TMB`; intervalos 80 % `[500,43, 10.453,01]` y 90 % `[48,28, 10.453,01]`. Baseline regional `1.977,50 TMB`; referencia histórica DPA Paita `252,71 TMB` (3 observaciones). |
| Monitoreo | Sin dato para octubre de 2025 en DPA Paita (`toneladas: null`); advierte meses sin dato. |
| Recuperación y respuesta | Sin resultados ni candidatos; abstención `umbral_no_calibrado`; respuesta: “No hay evidencia documental suficiente.” |
| Revisión humana | Solicitada por la app; no se envió decisión |

**Resultado:** el pronóstico se generó con advertencias y el monitoreo no pudo
confirmar un valor para el mes consultado. El escenario queda pendiente de
revisión; la recuperación documental no se considera aprobada.
=======
## Reproducibilidad

El CSV oficial local tiene 471.607 bytes y MD5
`7ada7591fd434855db3673f9d70299ef`, coincidente con su puntero DVC. El Parquet
regenerado tiene 4.653 filas y MD5 `a649c7faef6042f36d18ac348b0f8d66`, distinto
del puntero DVC `cd046d58f499ec5eb6156a8fa3db11a5`. Además, no existe remote DVC ni
objetos en caché; el escenario se puede repetir en este workspace, pero no en un
clon limpio todavía.

## Tiempos disponibles

La medición local de 30 ejecuciones del grafo reporta mediana 66,55 ms y P95
107,74 ms (`eval/tiempos_ml.json`). La medición de navegador de 10 ejecuciones
reporta mediana 414,71 ms y P95 452,04 ms
(`eval/tiempos_navegador_escenario_2.json`). Son mediciones de este entorno y
este escenario, no SLA ni comparación entre equipos. No se dispone aún de la
misma medición para los escenarios 1 y 3.
>>>>>>> c0ace0b (etapa 4)
