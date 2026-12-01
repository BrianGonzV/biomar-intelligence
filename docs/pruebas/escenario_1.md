# Escenario 1 — identificación visual y respaldo documental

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

