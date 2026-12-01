# Aclaraciones sobre el alcance y la evidencia del proyecto

Documento complementario para conversar con el docente. Su propósito es permitir una presentación transparente del prototipo sin atribuirle capacidades o validaciones que todavía no están demostradas. El informe principal presenta los componentes implementados y resultados medidos; aquí se registran con mayor detalle los aspectos parciales, límites de evaluación y discrepancias que conviene tener presentes durante la sustentación.

## 1. Qué es y qué no es el prototipo

**Se puede afirmar:** BioMar Intelligence integra una interfaz Streamlit, un predictor tabular regional, un módulo visual experimental, un recuperador documental, un chatbot conectado a Gemini y un grafo de herramientas LangGraph con etapa de revisión.

**No se debe afirmar:** que sea un sistema de fiscalización, que certifique especies, que determine legalidad o que su predicción sea apta para asignar cuotas o tomar decisiones de gestión. La clasificación visual es preliminar y el pronóstico no está validado para operación.

**Forma sugerida para explicarlo:** “El proyecto demuestra cómo se pueden integrar fuentes y modelos distintos en una herramienta de apoyo. Las salidas son indicativas y deben ser revisadas por una persona especialista; no reemplazan un procedimiento oficial.”

## 2. Pronóstico de desembarques

- La fuente principal cubre Piura; el modelo se evaluó de forma regional para pota, concha de abanico y merluza. El filtro por puerto permite examinar registros y referencias históricas, pero no equivale a un modelo de pronóstico entrenado y validado para cada puerto.
- La serie experimental incluye 165 observaciones, separadas en 111 de entrenamiento, 18 de validación y 36 de test. La evaluación es de un paso y supone que los datos anteriores al mes objetivo ya están disponibles.
- RF consiguió el mejor MAE puntual en test (3.698,34 TMB frente a 3.882,09 del baseline), pero su intervalo bootstrap de la diferencia incluyó cero. El baseline fue mejor en validación. No se debe presentar la diferencia de test como una mejora demostrada.
- Las bandas nominales de 80 % y 90 % cubrieron 25/36 y 28/36 casos, respectivamente, por debajo de su cobertura nominal.
- Los datos retrospectivos disponibles no conservan versiones históricas de publicación para demostrar qué dato estaba disponible exactamente en cada fecha.

**Cómo responder si preguntan por utilidad:** “El módulo sirve para mostrar tendencias y comparar un modelo con una referencia. La evaluación actual no demuestra una mejora concluyente y las bandas todavía están subcalibradas; por eso no proponemos usarlo para decisiones operativas.”

## 3. Visión artificial, etiquetas y `NO_IDENTIFICABLE`

- El inventario local registra 376 imágenes legibles. La evaluación más reciente usa 345 imágenes en split 207/69/69; las etiquetas se encuentran curadas internamente, pero no cuentan con revisión taxonómica independiente ni doble anotación completa.
- La model card vigente reporta macro-F1 0,838 y accuracy 0,928 para ResNet18 con embeddings congelados y regresión logística balanceada. Esos valores describen un experimento acotado, no una tasa esperada en campo.
- En una corrida actual, el fine-tuning obtuvo macro-F1 0,665 en validación y 0,757 en test, por debajo del método de embeddings congelados. No presentar el fine-tuning como el modelo ganador.
- El checkpoint que carga la interfaz está descrito como un artefacto histórico (`eval/vision/modelo.pt`), mientras que las métricas del experimento actual corresponden al split y los resultados más recientes. Antes de una demostración que dependa de la cifra 0,838, comprobar qué checkpoint está efectivamente cargado.
- `NO_IDENTIFICABLE` es una salida de abstención por confianza, no una clase entrenada ni un detector de especies fuera de catálogo. No existe un conjunto externo de especies no incluidas con el que se haya validado detección OOD.
- La evidencia de procedencia/licencia está registrada, pero para algunas imágenes las confirmaciones de uso y calidad provienen de información del equipo; no deben presentarse como una auditoría legal independiente.

**Cómo responder si preguntan por imágenes desconocidas:** “El sistema puede abstenerse cuando la confianza cae bajo el umbral, pero aún no hemos probado un conjunto externo de especies desconocidas. Por eso no afirmamos que detecte de forma confiable cualquier especie fuera del catálogo.”

## 4. RAG, umbral y evaluación del chatbot

- El corpus de demostración incluye tres documentos de IMARPE y 154 páginas; una página del artículo de pota requiere OCR. El corpus no es exhaustivo y no contiene un conjunto completo de normativa vigente.
- El benchmark de recuperación contiene 20 preguntas, con 13 consultas anotadas como contestables y 7 casos negativos. Las etiquetas no tienen verificación independiente; las métricas Hit@5, MRR y nDCG describen únicamente el ranking local bajo esas etiquetas.
- El umbral recomendado para modo demo tiene sensibilidad 1,00 y especificidad 0,286: clasifica como respaldadas las 13 preguntas positivas, pero también deja pasar 5 de 7 negativas. Las etiquetas fueron revisadas con asistencia de IA y no por un evaluador independiente. No presentarlo como umbral profesional ni como calibración definitiva.
- El artefacto del benchmark marca la evaluación generativa de 20 consultas como `not_run`. Aunque el chatbot está integrado con Gemini, no hay una evaluación comparativa terminada de respuestas sin RAG versus con RAG, ni una puntuación humana completa de fidelidad, cobertura y exactitud de citas.
- La verificación de citas asegura coincidencia con fragmento, documento y página; no demuestra que la fuente respalde semánticamente todas las oraciones.
- El chatbot depende de un servicio externo y puede fallar por disponibilidad, cuota o red. Se observó una respuesta HTTP 503 de Gemini durante el desarrollo. El sistema muestra el error y no debe presentarlo como una respuesta correcta del modelo.
- No afirmar que las preguntas adversariales prueban resistencia total frente a inyección indirecta. Las medidas del código reducen riesgos, pero no eliminan todas las formas de ataque.

**Cómo responder si preguntan por la calidad del chatbot:** “Medimos la recuperación de pasajes, no la calidad final de todas las respuestas generadas. La integración con Gemini funciona como componente de la demostración, pero la evaluación generativa completa queda como trabajo futuro.”

## 5. Agente y revisión humana

- El código contempla estado tipado, cuatro herramientas, trazas, rutas condicionales y una interrupción de revisión humana.
- Diferenciar que la capacidad de abrir una etapa de revisión está implementada de que todos los escenarios hayan sido validados con una decisión humana real y registrada.
- Los documentos de pruebas disponibles no son totalmente consistentes sobre el escenario 3: una descripción presenta una aprobación y otra advierte que la aprobación se produjo en un harness automatizado. No afirmar que el escenario fue aprobado por un especialista hasta confirmar evidencia verificable.
- La revisión humana del prototipo no representa validación oficial ni delega al sistema facultades regulatorias.

**Forma sugerida:** “El flujo puede detenerse para revisión y registra la decisión. En la evidencia de escenarios hay que distinguir la prueba automatizada de una aprobación real de un especialista.”

## 6. Datos, dependencias y reproducibilidad

- No hay remote DVC configurado. Los datos de imágenes y checkpoints son locales o se entregan por paquete; un clon limpio puede requerir recuperar ese paquete manualmente. No afirmar que DVC sincroniza los artefactos.
- Existe una inconsistencia documental: `datasheet_tabular.md` menciona versionamiento con DVC, mientras que el manual técnico actual indica que no se usa DVC ni existe un remote. Para la sustentación, tomar como estado operativo el manual técnico y describir que la reproducibilidad completa de archivos binarios requiere consolidar el paquete de entrega.
- El formulario RF1 valida un registro con Pandera y permite descargarlo como CSV, pero no lo incorpora automáticamente al dataset utilizado por los paneles o modelos.
- Las variables de clave del servicio Gemini deben configurarse localmente. Nunca mostrar, copiar al informe ni subir al repositorio el valor de `GOOGLE_API_KEY` o `GEMINI_API_KEY`.
- El notebook `02_experimentacion_vision.ipynb` cubre experimentación visual. El experimento tabular se encuentra principalmente en scripts y artefactos de `src/ml/` y `eval/ml/`; no existe un único notebook que consolide baseline, modelos candidatos, validación y test final.
- Al reproducir, usar una copia íntegra de datos, pesos y splits; verificar que los artefactos y el checkpoint correspondan a los resultados que se exponen.

## 7. Discrepancias entre artefactos que no deben mezclarse

1. **Visión:** documentos antiguos reportan split 214/72/72 y macro-F1 aproximado 0,824. La model card y el experimento actual reportan split 207/69/69 y macro-F1 0,838. Son corridas distintas; en el informe se usa la evaluación actual y no se combinan ambas cifras.
2. **Checkpoint de interfaz:** la model card identifica `eval/vision/modelo.pt` como checkpoint histórico local; los resultados actuales describen una evaluación experimental. Confirmar el archivo que efectivamente carga el equipo de demostración.
3. **RAG:** hay archivos de benchmark antiguos con 11 preguntas etiquetadas y resultados distintos. El informe utiliza `eval/rag_retrieval_benchmark.json`, con 20 preguntas, 13 etiquetas positivas disponibles y 7 negativos. No combinarlo con el archivo `rag_bm25_baseline.json`.
4. **DOI de Villon et al.:** algunas referencias internas contienen `10.1016/j.ecoinf.2018.01.007`. El DOI que corresponde al artículo citado es `10.1016/j.ecoinf.2018.09.007`; el informe final usa este último.
5. **Estado de Gemini:** la integración del proveedor está implementada, pero una respuesta correcta depende de la disponibilidad externa. No afirmar una evaluación comparativa completa de generación basada solo en pruebas manuales o en una llamada aislada.

## 8. Pruebas que se pueden mencionar con precisión

- La suite enfocada a RAG reportó 33 pruebas aprobadas en la validación reciente.
- Se probó el chat flotante en más de una vista de la aplicación y en viewport móvil.
- Estas comprobaciones no equivalen a afirmar que todas las pruebas de todo el repositorio pasen en la última versión ni que todos los escenarios integrales hayan sido validados.
- Si se presenta un número global de pruebas, volver a ejecutar la suite completa en la versión exacta de entrega y guardar su salida.

## 9. Información que el equipo debe completar antes de entregar

- Nombres de integrantes, contribuciones verificables y docente en la carátula.
- Versión o commit exacto del repositorio que se presentará.
- Evidencia de cuál checkpoint se carga en la demostración visual.
- Registro de decisiones humanas reales para los escenarios mostrados, si se afirma que ocurrieron.
- Resultado de una ejecución completa reciente de pruebas en la versión final.
- Cualquier autorización o permiso individual requerido para redistribuir imágenes, documentos o artefactos.

## 10. Respuesta breve si el docente pregunta por el estado general

> “Es un prototipo académico integrado. Ya conecta datos tabulares, clasificación visual, recuperación documental, Gemini y un agente con herramientas y revisión humana. Las métricas son experimentales: el pronóstico no demuestra una mejora concluyente, las etiquetas visuales requieren validación independiente y el benchmark RAG mide recuperación, no la calidad final de todas las respuestas. Por eso presentamos la solución como apoyo demostrativo, no como sistema operativo ni autoridad de decisión.”
