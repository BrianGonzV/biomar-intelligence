# Escenario 3 — flujo multimodal

**Estado: APROBADO EN LA APP por revisión humana; respuesta multimodal parcial.**

**Fecha:** 2026-12-01. **Entradas:** imagen
`data/raw/images/darwin_core_archive/concha_de_abanico/photo_004e541ae306042e.jpg`,
mes `2025-10`, DPA Paita y pregunta “Ficha científica de concha de abanico y
sus características biológicas”.

| Nodo | Salida observada |
|---|---|
| Visión | `CONCHA_DE_ABANICO`, confianza calibrada `0.8698`; modelo `resnet18-frozen-0c417c06b4cf`; estado `ok`; Grad-CAM `null`. |
| Pronóstico | `sin_historial`; la especie está fuera del piloto regional. Valor e intervalos no disponibles. |
| Monitoreo | Sin dato para octubre de 2025 en DPA Paita (`toneladas: null`). |
| Recuperación y respuesta | Sin resultados ni candidatos; abstención `umbral_no_calibrado`; respuesta: “No hay evidencia documental suficiente.” |
| Revisión humana | Se envió la decisión “Aprobar”; la app mostró el botón para descargar el informe revisado (.docx). La descarga del archivo no está confirmada. |

**Resultado:** la revisión humana aprobó el caso y la app generó el informe
revisado. La salida registrada sigue siendo parcial: el RAG no encontró
evidencia y la concha de abanico no tiene historial para ese pronóstico regional.
Esta decisión no aprueba la calibración del umbral RAG.
