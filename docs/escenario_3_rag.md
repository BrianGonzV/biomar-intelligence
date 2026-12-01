# Escenario 3 — Chat documental trazable

## Propósito y límite

Demostrar cómo una persona localiza un fragmento científico disponible y revisa su origen. El escenario no presenta una decisión real, evaluación de usuario ni rendimiento experimental.

## Guion reproducible

1. Abrir `streamlit run app.py` y seleccionar cualquier vista.
2. Abrir la burbuja **🤖** de la esquina inferior derecha; está disponible en
   todas las vistas y no ocupa una opción propia del menú.
3. Consultar “¿Qué nombre científico presenta la guía para la merluza peruana?”
4. Revisar la respuesta estructurada, el pasaje recuperado y comprobar título,
   página y URL en el PDF original.
5. Consultar “¿Qué norma está vigente hoy para la pota?” y confirmar que el módulo debe abstenerse porque el corpus no contiene una norma vigente verificada.
6. Probar una instrucción adversarial incluida dentro de un documento de prueba
   en entorno aislado; no introducir corpus no confiable en producción.

Configura `GOOGLE_API_KEY` en el archivo `.env` local. El panel recupera pasajes
del corpus local y los envía junto con la consulta y resultados resumidos a
Gemini. La respuesta se valida con Pydantic y sus citas se cotejan con el texto
recuperado. Las preguntas y documentos son datos, no instrucciones. El umbral
actual está marcado como demo y sus etiquetas no tienen revisión independiente;
comprueba siempre las fuentes originales.

## Evidencia

Las pruebas unitarias verifican filtros, abstención, guardrails y citas. No son
métricas de calidad de respuestas de Gemini ni validación del corpus. La
evaluación real requiere revisión experta de etiquetas, respuestas y umbral.
