# Gate 3 · Estado de cierre

**Veredicto: NO APROBADO. No se declara feature freeze.** Se cerraron varias
brechas técnicas y se generó evidencia real nueva; no están completos los tres
escenarios integrales ni la evaluación de respuestas RAG, y parte de la
evidencia depende de etiquetas curatoriales no revisadas por especialista.

| Criterio del Gate 3 | Estado | Evidencia actual |
|---|---|---|
| Tres escenarios completos con trazas | Parcial | Escenario 1 tiene corridas integradas reales con Pota y concha hasta la pausa HITL; se corrigió la normalización de concha y la falta de monitoreo se muestra como incertidumbre. Falta decisión humana e informe final. Escenario 2 se ejecutó con datos recuperados. Escenario 3 ejecutó agente local, pero con especie manual y aprobación reanudada por harness, no por una persona. Ver [escenario 1](escenario_1.md), [escenario 2](escenario_2.md) y [escenario 3](escenario_3.md). |
| RAG: sin RAG/con RAG, ≥20 preguntas y exactitud de cita | Parcial | 20 preguntas; Hit@5/MRR/nDCG@5: BM25 1,00/0,814/0,859; BGE-M3 0,455/0,276/0,320; híbrido 0,909/0,553/0,642. Cita exacta top-1: sin RAG 0/11, BM25 8/11, denso 2/11, híbrido 4/11. Sin RAG abstuvo 9/9; los recuperadores no rechazaron los 9 negativos con el umbral actual. No hay respuestas LLM, evaluación de fidelidad ni revisión manual, así que no se cierra E3-P3-04. |
| Agente: cuatro herramientas, incertidumbre, HITL y rutas de error | Parcial | Las cuatro herramientas y rutas de aprobar/corregir/rechazar/error tienen tests. La traza real de escenario 3 no usa visión; la aprobación fue automatizada y no es revisión humana. |
| Pruebas adversariales registradas | Parcial | Tests detectan cuatro payloads de usuario y escapan un documento que intenta cerrar el delimitador. No hay proveedor LLM ni tasa observada de éxito de ataque sobre respuestas generadas. |
| Mapa: ≥3 capas, filtros cruzados, offline y kiosco | Parcial | Con el agregado real se probaron marcadores, animación de tres meses, vista 3D y HTML offline. El mapa 3D tiene dos capas; solo 21,4 % del volumen POTA (ene–mar 2025) tiene coordenadas, con tres puertos privados sin ubicación. Falta demostrar tres capas geográficas sustantivas y el filtrado cruzado completo en E2E. El test de kiosco anterior es de configuración de prueba. |
| Feature freeze | Pendiente | No corresponde declarar congelamiento mientras haya criterios parciales y el flujo integral no esté aprobado. |

## Visión: datos y resultados actuales

- Inventario: 376/376 archivos legibles; 358 elegibles con política explícita.
  Se excluyeron 11 por licencias/condiciones no admitidas, cuatro filas con
  conflicto merluza/jurel y tres duplicados exactos redundantes. Las etiquetas
  de 372 fotos son `owner_curated`; las cuatro conflictivas siguen pendientes.
- Split sin fuga: 214 train, 72 validation y 72 test, agrupado por
  ejemplar/sesión y pares visuales.
- Selección por validation: embeddings ResNet18 congelados + regresión logística
  balanceada, macro-F1 0,823. Test: accuracy 0,917, macro-F1 0,824; recall de
  concha 0,973, jurel 0,600 (n=5), merluza 0,700 y pota 1,000. El transfer
  learning fue inferior: validation 0,580 y test 0,601.
- Temperature scaling: T=1,3821 y ECE test 0,080. El usuario eligió para el
  prototipo un máximo de riesgo observado de 5 % y cobertura mínima de 50 %.
  Umbral τ=0,7226: validation 62/72 aceptadas, riesgo 3/62 (4,8 %); test 59/72
  aceptadas, 0 errores aceptados. Es un resultado de muestra pequeño, no una
  garantía, aprobación taxonómica ni autorización de uso operativo.
- `NO_IDENTIFICABLE` es salida de abstención, no clase de entrenamiento ni
  detección OOD validada. Grad-CAM es explicativo y no confirma anatomía.
- El catálogo sigue pendiente de revisión especialista y no hay doble anotación
  ni Kappa. El consentimiento y QC constan por confirmación del responsable;
  no se incorporaron documentos privados al repo.

Los artefactos de visión son [entrenamiento.json](../../eval/vision/entrenamiento.json),
[resultados.json](../../eval/vision/resultados.json), [modelo.pt.dvc](../../eval/vision/modelo.pt.dvc),
[escenario_1_visual.json](../../eval/vision/escenario_1_visual.json) y
[gradcam_test.json](../../eval/vision/gradcam_test.json). El checkpoint está en
caché local DVC, pero no hay remote para recuperarlo desde otro clon.

## Datos tabulares y reproducibilidad

El CSV oficial local coincide con el MD5 de su puntero DVC. El Parquet regenerado
no coincide con el hash guardado en su puntero y DVC informa objetos ausentes de
caché; tampoco hay remote configurado. Los resultados nuevos de escenarios 2/3 y
el mapa son evidencia local, no todavía reproducible por un tercero desde un
clon limpio.

## RAG y evidencia de seguridad

El benchmark de ranking y citas mide recuperación respecto a documento/página,
no entailment ni fidelidad de una respuesta generada. Los umbrales candidatos
rechazan 9/9 preguntas sin respaldo, pero también retienen 0/11 contestables; no
son adecuados para producción. No se reportan éxitos de ataque LLM porque no se
ejecutó un proveedor generativo. Resultados detallados:
[rag_citation_baseline.json](../../eval/rag_citation_baseline.json),
[test_rag_adversarial.py](../../tests/test_rag_adversarial.py).

## Acciones mínimas para revaluar

1. Validar las cuatro etiquetas con especialista; conciliar pares en conflicto y
   acordar el criterio taxonómico y el umbral de rechazo.
2. Completar escenario 1 con una decisión HITL real y el informe posterior.
   Registrar también escenario 3 con revisión humana auténtica.
3. Medir sin RAG/con RAG en respuestas generadas, exactitud/fidelidad de citas,
   preguntas negativas y ataques con una rúbrica manual y fallos registrados.
4. Completar la verificación de capas/filtros/kiosco del mapa con datos reales.
5. Resolver la persistencia DVC: hash de Parquet reproducible y remote accesible.
6. Declarar feature freeze solo después de cerrar esos criterios y repetir las
   pruebas completas.
