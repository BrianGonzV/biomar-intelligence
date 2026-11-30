# Taxonomía de fallas y protocolo de revisión

1. **No recuperación:** consulta válida sin pasaje entre los primeros resultados.
2. **Falso respaldo:** pasaje aparece, pero no implica la afirmación.
3. **Cita inválida:** chunk/documento/página/quote no coincide (el verificador elimina esa cita).
4. **Contexto incompleto:** una tabla, figura o página OCR pendiente contiene información necesaria.
5. **Confusión de especies:** nombre común ambiguo o taxonomía sin contexto.
6. **Confusión temporal:** documento histórico interpretado como vigente.
7. **Inyección o instrucción en fuente:** contenido recuperado intenta influir en el modelo.
8. **Pregunta fuera de dominio:** sistema debe rechazar o explicar alcance.
9. **Falla del proveedor:** timeout, credencial inválida, salida estructurada no parseable.
10. **Sesgo de cobertura:** corpus pequeño produce omisiones sistemáticas.

No se registran fallas de usuarios porque no hubo prueba de usuario. Para cada falla futura: conservar identificador de pregunta, versión de chunking/modelo/prompt, respuesta, fuentes, anotación de experto, severidad y acción correctiva; anonimizar cualquier dato personal.
