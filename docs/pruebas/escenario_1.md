# Escenario 1 — identificación visual y respaldo documental

<<<<<<< HEAD
**Estado: EJECUTADO EN LA APP; pendiente de revisión humana.** La ejecución
técnica no valida por sí sola la etiqueta taxonómica ni aprueba la respuesta.

**Ejecución observada:** 2026-12-01, aplicación local en `http://127.0.0.1:8501`.

| Campo | Evidencia observada |
|---|---|
| Imagen | `data/raw/images/darwin_core_archive/concha_de_abanico/photo_004e541ae306042e.jpg` |
| SHA-256 | `4c28051db2e38c8a21063fa42fa989cbc809b3da1182181672fa07e83742d06a` |
| Predicción visual | `CONCHA_DE_ABANICO`, confianza calibrada `0.8698`; top-k: concha `0.8698`, pota `0.0808`, jurel `0.0349` |
| Modelo / estado | `resnet18-frozen-0c417c06b4cf` / `ok` |
| Grad-CAM | `null` |
| Recuperación y respuesta | Sin resultados ni candidatos; abstención `umbral_no_calibrado`; respuesta: “No hay evidencia documental suficiente.” |
| Revisión humana | La pantalla solicitó revisión; no se envió decisión |

**Resultado:** el flujo de visión y la abstención documental se ejecutaron. El
escenario no queda aprobado: una persona especialista debe verificar la especie
predicha y el umbral RAG continúa pendiente de calibración y aprobación.
=======
**Estado: escenario integral parcial; revisión humana y cierre pendientes.** El
conjunto local se auditó y dividió por ejemplar/sesión; se entrenaron dos
candidatos y se seleccionó el baseline de embeddings por macro-F1 de validación.
Además de la evaluación visual aislada, se ejecutó el agente local con fotos
reales de test de Pota y concha de abanico. Ambas trazas llegaron a la pausa de
revisión humana, sin decisión humana ni informe final.

## Evidencia visual

| Campo | Resultado |
|---|---|
| Inventario | 376 archivos legibles; 358 elegibles bajo la política provisional de licencia, curación y deduplicación. |
| Split | 214 train, 72 validation y 72 test; agrupación sin fuga por ejemplar/sesión y candidatos visuales. |
| Modelo seleccionado | ResNet18 ImageNet congelado + regresión logística balanceada; selección por validation, no por test. |
| Referencia de comparación | Macro-F1 en validation: mayoritaria 0,173; embeddings congelados 0,823; transfer learning 0,580. |
| Test del modelo seleccionado | n=72; accuracy 0,917; macro-F1 0,824. Recall: concha 0,973, jurel 0,600 (3/5), merluza 0,700 y pota 1,000. |
| Rechazo | Temperature scaling T=1,3821. Umbral experimental τ=0,723: validation acepta 62/72 (86,1 %) con riesgo observado 3/62 (4,8 %); test acepta 59/72 (81,9 %) con 0 errores aceptados. |
| Ejemplo real | Foto de concha de abanico, predicción correcta y confianza 0,870; Grad-CAM 224×224. La salida `identificar_especie` queda en estado `ok` con el umbral seleccionado. |
>>>>>>> c0ace0b (etapa 4)

El umbral de riesgo máximo 5 % y cobertura mínima 50 % fue elegido por el usuario
para el prototipo. No es aprobación especialista ni garantía de riesgo fuera de
esta muestra. El test de jurel contiene solo cinco imágenes; los metadatos de
ángulo e iluminación son `unknown`, por lo que no se puede evaluar rendimiento
por esas condiciones. `NO_IDENTIFICABLE` es abstención, no una clase entrenada ni
un detector OOD demostrado.

## Exclusiones y procedencia

- De 376 filas, 11 quedan fuera por licencia/condiciones no admitidas; cuatro
  registros con conflicto merluza/jurel siguen pendientes; tres duplicados
  exactos del mismo taxón apuntan a un registro canónico y no entran al modelo.
- Las etiquetas fueron curadas por el responsable del proyecto. No se hicieron
  doble anotación, conciliación taxonómica independiente ni cálculo de Kappa.
- El checkpoint está versionado mediante DVC en [modelo.pt.dvc](../../eval/vision/modelo.pt.dvc),
  pero no hay remote DVC: un clon no obtiene el peso ni las imágenes.
- Los resultados completos, predicciones y huellas están en
  [entrenamiento.json](../../eval/vision/entrenamiento.json),
  [resultados.json](../../eval/vision/resultados.json),
  [escenario_1_visual.json](../../eval/vision/escenario_1_visual.json) y
  [gradcam_test.json](../../eval/vision/gradcam_test.json).

## Limitación del escenario del Gate

La traza integrada demuestra foto → agente → pronóstico → monitoreo → recuperación
RAG filtrada por especie → pausa HITL. No demuestra todavía el flujo completo
foto → agente → ficha RAG filtrada por especie → decisión humana → informe:
no se registró una decisión de una persona y el grafo no emitió el informe.
Tampoco prueba imágenes fuera de catálogo, borrosas, difíciles o con múltiples
especies. El mapa de errores integral tampoco está completo.

### Corrida integrada local del 2026-11-30

Se usó la imagen de test `darwin_core_archive__pota__photo_7225ba55df2bb893.jpg`
(SHA-256 `e060b8e6d038e82a54f2d08cc5dd9fb2c6fdc6341316d76480e097b253901d26`),
con referencia `POTA`, DPA Paita y mes retrospectivo `2025-10`. La visión
identificó Pota y el grafo completó las cuatro herramientas antes de detenerse
para revisión humana. El tiempo observado hasta esa pausa fue 14,03 s; visión
consumió 13,15 s. No se usó proveedor LLM.

| Componente | Resultado observado |
|---|---|
| Pronóstico | Estado `estimado`, 7 815,94 TMB regionales; intervalo 80 % [500,43; 10 453,01] e intervalo 90 % [48,28; 10 453,01]. El propio modelo advierte que la mejora sobre el baseline no quedó demostrada en test y que la proyección es experimental. |
| Monitoreo | La herramienta respondió sin error, pero toneladas y variación fueron `null`; el mes consultado no tiene observación mensual disponible. |
| RAG | Cinco pasajes; todos pertenecen a `IMARPE-POTA-BIOLOGIA-2018`, especie `Dosidicus gigas`. Confirma recuperación taxonómicamente alineada para Pota, pero no diversidad de fuentes ni exactitud de respuesta generada. |
| Revisión humana | El grafo pausó para revisión con la incertidumbre “El intervalo del pronóstico es amplio.” No se reanudó ni se registra aprobación, corrección o rechazo. |

La evidencia de la corrida Pota está en
[escenario_1.json](../../eval/escenario_1.json). El escenario continúa parcial:
la revisión humana real y la generación del informe tras esa decisión siguen
pendientes.

### Diagnóstico de concha de abanico

Las pruebas directas previas al arreglo confirmaron el desajuste: visión entrega
`CONCHA_DE_ABANICO`, mientras que forecast y RAG esperan `CONCHA DE ABANICO`.
El agente ahora normaliza el nombre antes de llamar esas herramientas. En la
corrida integrada real posterior al cambio, la foto de test fue clasificada como
concha (confianza calibrada 0,870); forecast estimó 2 943,46 TMB regionales con
intervalo de 90 % [48,28; 5 976,14], aunque la referencia del puerto tiene cero
observaciones. RAG recuperó cinco pasajes del protocolo IMARPE de
`Argopecten purpuratus`. El monitoreo no encontró toneladas observadas y esa
ausencia llegó explícitamente a la pausa HITL junto con la amplitud del
pronóstico.

La nueva traza se conserva en
[escenario_1_concha.json](../../eval/escenario_1_concha.json); la reproducción
del problema antes del arreglo, en
[diagnostico_concha_integracion.json](../../eval/diagnostico_concha_integracion.json).
No se registró decisión humana ni se generó informe final, así que el escenario
todavía no está completo.
