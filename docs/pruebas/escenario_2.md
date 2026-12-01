# Escenario 2 · Puerto y mes (E4-P1-02)

**Entradas:** DPA Paita, pota, octubre de 2025. Se ejecutó contra el corte DIREPRO
de julio de 2026 en modo retrospectivo, usando observaciones previas al objetivo.

| Nodo | Salida observada |
|---|---|
| Pronóstico | RF estima 7.815,94 TMB para Piura. El baseline regional y el promedio histórico regional del mes son 1.977,50 TMB. |
| Monitoreo | El promedio de octubre para DPA Paita es 252,71 TMB en tres años previos. El informe de monitoreo de octubre de 2024 registra 4,70 TMB en ese puerto. |
| Recuperación | La ficha RD 00162-2025-PRODUCE/DGSFS-PA documenta una suspensión extractiva de pota desde el 10 de septiembre de 2025. Se consultó como antecedente, con relevancia 0,450. La ficha no confirma el estado regulatorio de octubre. |
| Síntesis | Intervalo de 80 % de 500,43 a 10.453,01 TMB y de 90 % de 48,28 a 10.453,01 TMB. Se activó la advertencia de revisión humana por el ancho del intervalo. |

El test independiente registró 25.469,91 TMB regionales para ese mes. El error fue
una subestimación de 17.653,97 TMB y el valor observado quedó fuera de las dos
bandas. Esta cifra proviene de la evaluación y se usa aquí para contrastar el
resultado del escenario.

[Traza JSON](../../eval/escenario_2.json) · [Casos de prueba](../../eval/agente_tareas_ml.csv) ·
[Fuente PRODUCE](https://www.gob.pe/institucion/produce/normas-legales/7133366-00162-2025-produce-dgsfs-pa)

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
