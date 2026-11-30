# Riesgos, límites y mapeo orientativo

| Riesgo | Mitigación implementada | Riesgo residual / verificación pendiente |
|---|---|---|
| Cita inventada o página incorrecta | IDs y página comprobados contra chunks recuperados; cita literal | LLM puede formular afirmaciones no enumeradas en `claims`; validar afirmación por afirmación y especialistas |
| Inyección indirecta en PDF | Documentos delimitados como datos; patrón básico de detección; ingesta con aprobación | Detectores regex incompletos; defensa de mejor esfuerzo. Contenido puede inducir errores |
| Norma vencida | Campos de vigencia y no indexar documentos normativos no revisados | Requiere verificación oficial actual antes de respuesta regulatoria |
| Corpus sesgado/incompleto | Datasheet, atribución y límites visibles | Dos documentos no cubren toda pesquería ni diversidad regional |
| Filtración de datos | Sin secretos en repo; memoria efímera en proceso | Proveedor externo puede procesar prompts si se configura; revisar términos y no enviar datos sensibles |
| Recomendación fuera de dominio | UI de ética, rechazo conservador previsto | Guardrail lexical no basta; faltan pruebas con usuarios y especialista |

## Relación orientativa con NIST AI RMF / GenAI Profile

Este mapeo es una guía de discusión, no certificación ni evaluación formal de conformidad. NIST AI RMF 1.0 organiza actividades Govern, Map, Measure, Manage; el perfil GenAI NIST AI 600-1 agrega riesgos de IA generativa. BioMar registra procedencia/riesgos (Govern), delimita usuarios/corpus y contexto (Map), requiere evaluación automatizada y humana aún pendiente (Measure), y aplica abstención/revisión/corrección (Manage). Evidencia actual insuficiente para declarar que los riesgos están controlados. Referencias: https://doi.org/10.6028/NIST.AI.100-1 y https://doi.org/10.6028/NIST.AI.600-1.
