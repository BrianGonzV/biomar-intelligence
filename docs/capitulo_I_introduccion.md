# Capítulo I. Introducción (borrador para revisión)

## 1.1 Realidad problemática

La toma de decisiones sobre recursos hidrobiológicos requiere interpretar registros, fuentes científicas y documentación institucional. BioMar Intelligence reúne módulos de análisis de desembarques, visión computacional y recuperación documental. Cada salida tiene un alcance distinto: un pronóstico estima una serie bajo supuestos estadísticos; una clasificación visual propone una etiqueta desde una imagen; un RAG recupera pasajes textuales. Ninguna salida sustituye la revisión profesional.

Como indicador acotado, la inspección documentada del conjunto abierto de desembarques de Piura encontró 50 filas sin especie y volumen entre 4,703 registros del corte enero de 2022–julio de 2026. Este conteo puntual evidencia una necesidad de calidad y trazabilidad en ese archivo, pero no debe generalizarse al sector ni atribuirse a una causa sin un estudio específico (Gobierno Regional de Piura, ficha de datos abiertos; ver `docs/informe_viabilidad.md`).

## 1.2 Contexto, causas y consecuencias

La información sobre especies y pesquerías aparece distribuida entre registros operativos, guías de identificación, estudios científicos y normas con periodos de vigencia. La fragmentación documental, los campos no reportados y la diferencia entre fechas de publicación y vigencia pueden dificultar una consulta rápida. Las consecuencias posibles —que requieren confirmación con especialistas— incluyen consultas más lentas, dificultad para localizar evidencia y riesgo de citar documentos fuera de contexto.

El corpus inicial no representa toda la producción científica ni toda la normativa aplicable. Incluye una guía de peces de arrastre de IMARPE (2018) y un artículo técnico sobre pota (2018), ambos con licencia CC BY 4.0 verificada en el repositorio institucional. No se presentan como normativa vigente.

## 1.3 Justificación de una solución híbrida

El proyecto propone integrar análisis tabular, visión y recuperación documental en una interfaz. Para el componente documental, RAG recupera pasajes antes de generar texto y permite asociar afirmaciones con páginas. La arquitectura debe separar las modalidades y permitir abstenerse cuando no exista evidencia. Esta es una decisión de diseño fundamentada en literatura RAG (Lewis et al., 2020), no una mejora de desempeño ya demostrada en BioMar.

## 1.4 Pregunta guía

¿Cómo diseñar e integrar un prototipo multimodal que facilite la exploración de información pesquera mediante análisis de datos, apoyo visual y recuperación documental trazable, manteniendo explícitos sus límites y la supervisión humana?

## 1.5 Objetivos

El objetivo oficial debe transcribirse desde el Plan Maestro y validarse con el equipo antes de cierre. Como formulación de trabajo (no atribuida como objetivo aprobado): diseñar e implementar un prototipo de apoyo a la consulta de información pesquera que integre análisis de desembarques, visión computacional y recuperación de fuentes documentales verificables.

Objetivos específicos de trabajo: (1) preparar datos y modelos de análisis temporal; (2) preparar un flujo de visión con datos autorizados y evaluación separada; (3) construir una base documental con extracción por página, recuperación híbrida, citas y abstención; (4) evaluar componentes con conjuntos trazables y documentar errores, limitaciones y necesidades de validación.

## 1.6 Alcance y delimitaciones

El módulo RAG actual procesa tres documentos IMARPE seleccionados y autorizados: una guía de peces de arrastre, un artículo de pota y un protocolo de concha de abanico. No hay todavía una fuente aprobada sobre jurel; una fuente candidata se excluyó por conflicto de licencia. Las páginas vacías/escaneadas se marcan para revisión OCR. Las preguntas de prueba no equivalen a evaluación con especialistas. No se afirma vigencia normativa, superioridad de embeddings, exactitud clínica/ecológica, impacto sobre decisiones ni validación de usuarios. Entrevistas, aprobación ética, expansión del corpus, mediciones comparativas y aprobación del objetivo oficial siguen pendientes.

## Referencias de esta sección

Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS. https://arxiv.org/abs/2005.11401

Gobierno Regional de Piura. (s. f.). *Volumen de desembarque mensual de recursos hidrobiológicos por puerto y especie*. Portal Nacional de Datos Abiertos. https://www.datosabiertos.gob.pe/dataset/volumen-de-desembarque-mensual-de-recursos-hidrobiol%C3%B3gicos-por-puerto-y-por-especie-en-la
