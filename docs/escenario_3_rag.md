# Escenario 3 — Consulta documental trazable

## Propósito y límite

Demostrar cómo una persona localiza un fragmento científico disponible y revisa su origen. El escenario no presenta una decisión real, evaluación de usuario ni rendimiento experimental.

## Guion reproducible

1. Abrir `streamlit run app.py` y elegir **Asistente**.
2. Consultar “¿Qué nombre científico presenta la guía para la merluza peruana?”
3. Revisar el pasaje recuperado y comprobar título, página y URL en el PDF original.
4. Consultar “¿Qué norma está vigente hoy para la pota?” y confirmar que el módulo debe abstenerse porque el corpus no contiene una norma vigente verificada.
5. Probar una instrucción adversarial incluida dentro de un documento de prueba en entorno aislado; no introducir corpus no confiable en producción.

El panel actual enseña pasajes recuperados y hace explícita la ausencia de proveedor LLM. Para activar la cadena debe configurarse proveedor/modelo, construir índice opcional y revisar las protecciones; el guion de integración está en `src/rag/chain.py`.

## Evidencia

Las pruebas unitarias de lógica usan dos fragmentos de fixture y verifican filtros, abstención, citas, memoria y guardrails. No son métricas de recuperación del corpus. La evaluación real requiere revisión experta de etiquetas, elección de umbral y un modelo accesible.
