<<<<<<< HEAD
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
=======
# Escenario 3 — ficha de especie y reporte con fuente

**Estado: integración local ejecutada; aprobación real pendiente.** El flujo
LangGraph usó herramientas locales y generó una traza. La especie se indicó
manualmente (`POTA`), la foto fue `null` y la decisión de aprobación la reanudó
un harness automatizado. No equivale a aprobación de usuario ni de especialista.

## Resultado observado

- Entrada: POTA, DPA Paita, octubre de 2025.
- Herramientas ejecutadas: `pronosticar_desembarque`,
  `generar_reporte_monitoreo` y `buscar_ficha_especie`; la herramienta visual se
  omitió por falta de imagen. El pronóstico y monitoreo devolvieron datos locales.
- La búsqueda recuperó cinco pasajes del documento IMARPE sobre biología y
  pesquería de Pota (`IMARPE-POTA-BIOLOGIA-2018`, especie `Dosidicus gigas`).
  La recuperación está alineada con el taxón, pero no mide fidelidad de una
  respuesta generada ni diversidad de fuentes.
- Incertidumbres conservadas: especie manual y intervalo de pronóstico amplio.
- La respuesta automática de prueba fue `aprobar`; no es evidencia de revisión
  humana efectiva.

La traza con interrupción, herramientas, resultados y nota del harness está en
[escenario_3.json](../../eval/escenario_3.json). No se presenta como respuesta
generativa de LLM ni como resultado de resistencia a inyección.

## Bloqueos restantes

- Repetir el flujo con imagen clasificada; la corrida actual usó especie manual.
- Ejecutar la interrupción con una persona y registrar su decisión auténtica.
- Normalizar el identificador de concha entre visión, forecast y RAG; ver
  [diagnóstico de integración](../../eval/diagnostico_concha_integracion.json).
- Completar la evaluación RAG de respuestas y citas, no solo el ranking de
  recuperación.
>>>>>>> c0ace0b (etapa 4)
