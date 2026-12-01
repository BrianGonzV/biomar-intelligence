# Matriz de riesgos al cierre de Etapa 4

**Estado:** borrador basado en los artefactos locales; revisión cruzada del equipo
pendiente. Los riesgos no se consideran cerrados por tener tests de unidad.

| Riesgo | Nivel | Evidencia actual | Mitigación / estado |
|---|---|---|---|
| Etiquetas visuales incorrectas o ambiguas | Alto | Curación `owner_curated`; cuatro conflictos merluza/jurel; no hay doble anotación ni revisión especializada | Sesión con especialista, adjudicar conflictos y actualizar etiquetas; pendiente |
| Generalización visual sobrestimada | Alto | Test n=72; solo cinco jureles; ángulo e iluminación `unknown` | Declarar límites, evaluar muestra externa y fotos difíciles; no aprobado para uso operativo |
| Respuesta RAG sin respaldo o cita incorrecta | Alto | 20 preguntas de recuperación; benchmark no mide fidelidad de respuesta generada | Revisar citas manualmente; evaluación LLM y calibración de umbral diferidas por decisión del equipo |
| Desajuste de etiquetas impide recuperar la ficha correcta | Alto | La visión emite `CONCHA_DE_ABANICO`; el agente ahora normaliza al nombre canónico y el escenario integrado recuperó el protocolo correcto | Mitigado en el agente y cubierto por regresión; verificar otros consumidores del contrato |
| El monitoreo puede devolver herramienta `ok` sin dato mensual | Medio-alto | El grafo ahora incluye la ausencia de toneladas como incertidumbre; confirmado en la pausa HITL de la corrida de concha | Mitigado en la presentación al usuario; sigue pendiente incorporar observaciones reales para ese filtro |
| Acción del agente sin revisión humana real | Alto | Pruebas automáticas de `interrupt()`; escenario 3 fue reanudado por harness | Completar una ejecución con decisión real y registrar evidencia; pendiente |
| Reproducibilidad en otro equipo | Alto | Dataset/modelo locales; Parquet difiere del hash DVC; remote DVC diferido | No declarar reproducibilidad por clon limpio; resolver al final si hay tiempo |
| Error del pronóstico en picos de desembarque | Alto | Diferencia RF-baseline incluye cero; intervalos 80/90 % con cobertura inferior a nominal | Mostrar baseline, bandas y limitación; no usar para cuotas ni fiscalización |
| Cobertura espacial incompleta | Medio-alto | Cerca de 21,4 % del volumen POTA analizado tiene coordenadas; hay puertos sin ubicación | Mostrar cobertura y tabla; no imputar coordenadas ni presentar coropleta de puertos |
| Inyección en prompts o documentos | Medio-alto | Tests de delimitadores y payloads; sin medición con respuestas LLM | Mantener solo lectura y guardrails; prueba cuantitativa con LLM diferida |
| Falla de red o equipo en feria | Medio | E2E local de modo offline/kiosco; mapa físico y proyector aún no probados | Completar [checklist_feria.md](checklist_feria.md), respaldar equipo y registrar limitaciones |

La priorización final, responsable y aceptación del riesgo deben firmarse por el
equipo. No cerrar riesgos que dependan de una prueba aún no ejecutada.
