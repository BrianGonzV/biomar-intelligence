# BioMar Intelligence
## Sistema multimodal de identificación de recursos hidrobiológicos y análisis de desembarques

**Universidad Nacional de Trujillo**<br>
Facultad de Ingeniería · Escuela de Ingeniería de Sistemas<br>
Curso: Sistemas Inteligentes · VI ciclo · Grupo 09<br>
Semestre: 2026-II<br>
Trujillo, Perú · 2026

**Integrantes y contribuciones:** completar con los nombres y la bitácora real del equipo.<br>
**Docente:** completar según la información del curso.

## Resumen

La revisión de desembarques pesqueros combina registros tabulares, identificación visual de recursos y consulta de documentación especializada. BioMar Intelligence es un prototipo académico que integra estos tipos de evidencia en una aplicación Streamlit para apoyar la revisión y la elaboración de informes de tendencias, sin sustituir el criterio de especialistas ni las decisiones oficiales. El desarrollo siguió un flujo iterativo inspirado en CRISP-DM y organizó tres componentes analíticos: un pronóstico mensual regional para Piura, un clasificador visual experimental de cuatro especies y un asistente documental con recuperación aumentada por generación (RAG), conectado a un modelo Gemini mediante LangChain. Un grafo LangGraph coordina herramientas locales de visión, pronóstico, monitoreo y búsqueda documental, registra trazas y permite una etapa de revisión humana.

La evaluación tabular utilizó 165 observaciones mensuales de tres especies, separadas temporalmente en entrenamiento (111), validación (18) y prueba (36). En test, Random Forest obtuvo MAE de 3.698,34 TMB, frente a 3.882,09 TMB del baseline estacional; el intervalo bootstrap de la diferencia incluyó cero, por lo que la mejora no se considera concluyente. En visión, el experimento con embeddings congelados de ResNet18 y regresión logística balanceada alcanzó macro-F1 de 0,838 y accuracy de 0,928 en el split de prueba. En recuperación documental, BM25 alcanzó Hit@5 de 0,923 en 13 consultas con etiquetas de relevancia disponibles, como resultado exploratorio de ranking. Estas cifras describen una demostración controlada y no acreditan desempeño operativo.

**Palabras clave:** pesca, desembarques, aprendizaje automático, visión computacional, recuperación de información, RAG, agente, revisión humana.

## Abstract

Reviewing fishery landings requires working with tabular records, visual evidence, and specialized documents. BioMar Intelligence is an academic prototype that brings these evidence types together in a Streamlit application to support record review and trend reporting; it does not replace specialists or official decisions. Development followed an iterative process inspired by CRISP-DM and produced three analytical components: a monthly regional landing forecast for Piura, an experimental image classifier for four species, and a document assistant using retrieval-augmented generation (RAG) with a Gemini model connected through LangChain. A LangGraph workflow coordinates local vision, forecasting, monitoring, and document-search tools, records execution traces, and provides a human-review stage.

The tabular evaluation used 165 monthly observations for three species, split chronologically into training (111), validation (18), and test (36). On the test set, Random Forest achieved an MAE of 3,698.34 metric tons (gross), compared with 3,882.09 for the seasonal baseline. The bootstrap confidence interval for the paired difference included zero; therefore, the improvement is not considered conclusive. In the vision experiment, frozen ResNet18 embeddings with balanced logistic regression achieved a test macro-F1 of 0.838 and accuracy of 0.928. For document retrieval, BM25 achieved Hit@5 of 0.923 on 13 queries with available relevance labels, an exploratory ranking result. These figures describe a controlled demonstration and do not establish operational performance.

**Keywords:** fisheries, landings, machine learning, computer vision, information retrieval, RAG, agent, human review.

## Índice

- [I. Introducción](#i-introducción)
- [II. Antecedentes y bases teóricas](#ii-antecedentes-y-bases-teóricas)
- [III. Objetivos](#iii-objetivos)
- [IV. Metodología](#iv-metodología)
- [V. Implementación](#v-implementación)
- [VI. Resultados y discusión](#vi-resultados-y-discusión)
- [VII. Conclusiones](#vii-conclusiones)
- [VIII. Recomendaciones](#viii-recomendaciones)
- [Referencias](#referencias)
- [Anexos y evidencia reproducible](#anexos-y-evidencia-reproducible)

---

# I. Introducción

## 1.1 Contexto y realidad problemática

El seguimiento de los recursos hidrobiológicos requiere interpretar registros de desembarque y consultar información técnica con suficiente contexto para evitar confundir una estimación con una observación confirmada. En un flujo de revisión pueden intervenir, por ejemplo, el nombre de una especie informado en una tabla, una fotografía de un ejemplar y una ficha científica o técnica. Cada fuente tiene alcances diferentes: un registro histórico describe lo reportado, una imagen permite proponer una clasificación visual y un documento aporta evidencia textual dentro de su cobertura. La integración de estas fuentes es útil como apoyo, pero no convierte automáticamente una predicción en una medición ni una etiqueta visual en una determinación taxonómica oficial.

El conjunto tabular empleado por el prototipo procede de registros de desembarque de DIREPRO Piura (Gobierno Regional de Piura, s. f.). En el corte analizado contiene 4.703 filas, 15 puntos de desembarque, 169 especies y 55 meses entre enero de 2022 y julio de 2026. La ficha de datos registra 50 filas sin especie ni volumen y una fila con especie cuyo volumen no está informado. Estos valores evidencian aspectos concretos de completitud en el archivo analizado; no deben interpretarse como una tasa general de subregistro pesquero ni extrapolarse a otras regiones.

El problema abordado es, por tanto, acotado: facilitar la exploración de información histórica y relacionarla con evidencia visual y documental en una interfaz demostrable. En esta versión el componente predictivo se centra en Piura y tres especies, mientras que el catálogo visual se restringe a cuatro clases propuestas. El sistema se diseñó como instrumento académico de apoyo a la revisión, no como plataforma de fiscalización, determinación de cuotas o verificación de cumplimiento.

## 1.2 Pregunta de investigación

¿Puede un prototipo multimodal que combine visión computacional, pronóstico de desembarques y recuperación documental apoyar la revisión preliminar de registros pesqueros, presentando por separado sus predicciones, hallazgos visuales y fuentes textuales, y conservando una etapa de revisión humana?

## 1.3 Justificación

La justificación técnica consiste en integrar métodos con funciones diferenciadas: modelos tabulares para estimar tendencias, visión para sugerir una clase entre las especies piloto y RAG para localizar fragmentos pertinentes en documentos seleccionados. LangGraph permite organizar estas operaciones como herramientas explícitas, en lugar de ocultarlas dentro de una respuesta libre del modelo de lenguaje. Una interfaz única facilita la demostración del flujo y muestra al usuario de dónde procede cada tipo de resultado.

La justificación académica está en comparar el prototipo con referencias sencillas y conservar evidencia medible. El pronóstico se contrasta con un baseline estacional; el clasificador visual se compara con una referencia mayoritaria; el recuperador se evalúa con métricas de ranking. La evaluación separada hace posible explicar tanto resultados favorables como casos en los que no se demuestra una ventaja. La documentación de procedencia, particiones, métricas y advertencias contribuye a una presentación reproducible y responsable.

## 1.4 Alcance y delimitaciones

El prototipo:

1. Explora datos de desembarque de Piura y presenta tendencias y proyecciones regionales para pota, concha de abanico y merluza.
2. Recibe una imagen y propone una clase visual dentro de un catálogo experimental de cuatro especies.
3. Recupera fragmentos de tres documentos de IMARPE seleccionados para la demostración y muestra metadatos de fuente.
4. Ofrece un chatbot en una burbuja flotante disponible desde las vistas de la aplicación.
5. Orquesta herramientas locales mediante LangGraph y expone trazas y una etapa de revisión humana.

La fotografía no acredita por sí sola especie legal, talla permitida ni cumplimiento normativo. El pronóstico es regional y experimental; la selección de un puerto en la interfaz permite explorar observaciones o referencias históricas, pero no transforma el modelo en un predictor entrenado por puerto. La documentación recuperable tampoco constituye un corpus normativo exhaustivo ni garantiza que una fuente esté vigente. Cualquier interpretación que implique identificación oficial, regulación, sanciones o manejo de recursos debe verificarse por personal competente.

# II. Antecedentes y bases teóricas

## 2.1 Antecedentes científicos

Los antecedentes se seleccionaron por su relación con predicción de desembarques, clasificación de peces, recuperación de información y agentes con modelos de lenguaje (Lewis et al., 2020; Salman et al., 2016; Yáñez et al., 2017). Sus resultados son evidencia de otros estudios; no son métricas atribuibles a BioMar.

| Referencia | Problema y método | Aporte para el diseño | Límite de transferencia |
|---|---|---|---|
| Yáñez et al. (2017) | Modelado de desembarques de anchoveta y sardina del norte de Chile con redes neuronales y variables ambientales. | Muestra la pertinencia de estudiar relaciones temporales y ambientales en desembarques. | Región, especies y datos distintos; sus métricas no se trasladan a Piura. |
| Tomalá-Solano et al. (2025) | Modelos ARIMA para proyectar el precio de harina de pescado usando temperatura superficial y producción de *Engraulis ringens*. | Motiva distinguir asociación estadística de causalidad y validar cada serie localmente. | El objetivo es precio de harina, no desembarque mensual de las especies del prototipo. |
| Villon et al. (2018) | Aprendizaje profundo para identificar peces de arrecife en imágenes submarinas. | Sustenta la viabilidad metodológica de clasificar peces visualmente y la necesidad de evaluar las imágenes de prueba. | Arrecifes, clases y condiciones diferentes de las fotografías locales. |
| Salman et al. (2016) | Clasificación de peces en entornos submarinos no controlados mediante aprendizaje profundo. | Destaca la influencia de pose, entorno e iluminación en la visión. | Los conjuntos y condiciones no representan el dataset de BioMar. |
| Lewis et al. (2020) | Generación aumentada por recuperación para tareas de lenguaje con conocimiento externo. | Fundamenta separar la recuperación de pasajes de la generación de una respuesta. | El resultado depende del corpus y de la calidad del recuperador; no basta con añadir RAG para asegurar fidelidad. |
| Cormack et al. (2009) | Fusión de rankings mediante Reciprocal Rank Fusion. | Ofrece una estrategia conocida para combinar listas de resultados cuando hay varios recuperadores. | No define umbrales universales de pertinencia para un corpus pesquero local. |
| Es et al. (2023) | Métricas automatizadas para evaluar componentes de sistemas RAG. | Refuerza la evaluación diferenciada de recuperación, contexto y respuesta. | Las métricas automáticas no reemplazan la revisión humana ni una referencia de verdad adecuada. |
| Yao et al. (2023) | ReAct, integración de razonamiento y acciones de modelos de lenguaje. | Orienta el uso de herramientas explícitas y trazables. | La ejecución de herramientas necesita límites, control de errores y supervisión. |
| Abdelnabi et al. (2023) | Análisis de inyección indirecta de instrucciones en aplicaciones conectadas a LLM. | Motiva tratar documentos recuperados como datos no confiables y no como instrucciones. | Ninguna medida aislada constituye una defensa universal frente a inyección. |

La matriz bibliográfica inicial se conserva en [matriz_antecedentes.md](./matriz_antecedentes.md). La referencia de Villon se normaliza en este informe con el DOI `10.1016/j.ecoinf.2018.09.007`, que corresponde al artículo y sus datos editoriales.

## 2.2 Bases teóricas

### Aprendizaje supervisado y series temporales

En aprendizaje supervisado, un modelo estima una salida a partir de variables de entrada y ejemplos etiquetados. Para el pronóstico, el objetivo es el desembarque mensual reportado, expresado en toneladas métricas brutas. El baseline estacional sirve como punto de comparación: un modelo más complejo solo es informativo si mejora el error bajo una partición válida y si esa mejora es suficientemente consistente.

La evaluación temporal debe respetar el orden de observación. Utilizar información posterior al mes objetivo introduciría fuga de datos y produciría una estimación irreal. En BioMar se utilizaron particiones cronológicas y variables rezagadas; el protocolo supone que el registro del mes previo ya está disponible para pronosticar el siguiente.

### Visión computacional y transferencia de aprendizaje

Una red convolucional transforma una imagen en representaciones jerárquicas de patrones visuales. La transferencia de aprendizaje aprovecha pesos preentrenados para reducir la necesidad de entrenar desde cero. Estudios de identificación de peces han mostrado la importancia de evaluar imágenes y condiciones del dominio específico (Salman et al., 2016; Villon et al., 2018). En el experimento seleccionado, ResNet18 se utilizó como extractor congelado de características y las representaciones se clasificaron con regresión logística balanceada. El resultado representa clasificación dentro de las clases incluidas, no identificación universal de organismos.

Macro-F1 promedia el F1 de cada clase con igual ponderación, lo que evita que la clase más frecuente domine por completo el indicador. La accuracy, por su parte, expresa la proporción global de predicciones correctas. Ambas métricas se interpretan junto con el soporte de cada clase y una matriz de confusión.

### Modelos de lenguaje, LangChain y salidas estructuradas

Un modelo de lenguaje genera texto a partir de una instrucción y un contexto. En un sistema responsable, la redacción del modelo no debe ocultar la diferencia entre un dato calculado, una predicción estadística, una sugerencia visual y un pasaje citado. LangChain aporta componentes para construir plantillas, invocar el modelo y validar resultados; Pydantic permite representar un contrato de salida estructurado y rechazar campos que no cumplan el esquema esperado.

En BioMar, el proveedor externo es Gemini y el nombre del modelo se configura mediante variables de entorno. La clave de acceso se mantiene fuera del código. La llamada al LLM no recibe imágenes: recibe la consulta y el contexto textual autorizado para la síntesis.

### Recuperación aumentada por generación

RAG combina una etapa de recuperación de información con una etapa de generación condicionada por los pasajes recuperados (Lewis et al., 2020). El proceso requiere preservar metadatos como documento, página e identificador del fragmento para que la respuesta pueda enlazarse a su evidencia. Una métrica de ranking como Hit@5 indica si algún fragmento etiquetado como pertinente aparece entre los cinco primeros; no mide por sí sola si una respuesta generada es correcta, completa o fiel. La evaluación debe considerar por separado recuperación y generación (Es et al., 2023). La fusión de rankings, como Reciprocal Rank Fusion (Cormack et al., 2009), es una alternativa de la literatura y no debe confundirse con las métricas BM25 reportadas para este prototipo.

La verificación local de citas en BioMar comprueba la correspondencia de una cita con un fragmento recuperado y sus metadatos. Esa comprobación técnica mejora la trazabilidad, pero no prueba que cada afirmación de una respuesta se desprenda semánticamente de la fuente.

### Agentes y control humano

Un agente utiliza un estado y herramientas para realizar operaciones más allá de la generación de texto (Yao et al., 2023). LangGraph modela el flujo como nodos y rutas condicionales. Una traza permite revisar qué herramientas se invocaron, qué resultado produjo cada paso y en qué punto se detuvo el proceso. La revisión humana permite que una persona apruebe, corrija o rechace un informe propuesto. Dado que el contenido externo puede incluir instrucciones maliciosas, debe tratarse como dato y no como autoridad de ejecución (Abdelnabi et al., 2023). En un dominio regulado, este mecanismo debe conservar la responsabilidad de la decisión en la persona competente.

# III. Objetivos

## 3.1 Objetivo general

Diseñar, implementar y evaluar un sistema inteligente integrado para apoyar la revisión de registros y la elaboración de informes de tendencias en el contexto de pesca y gestión de recursos hidrobiológicos, utilizando aprendizaje automático, visión computacional y un asistente fundamentado en documentos con RAG y LangGraph.

## 3.2 Objetivos específicos

1. Caracterizar el problema, los usuarios, las restricciones y las métricas de aceptación del prototipo.
2. Preparar datos de desembarque para construir un baseline temporal y comparar modelos de regresión.
3. Preparar un conjunto de imágenes de especies piloto y evaluar un clasificador visual con particiones separadas.
4. Implementar un asistente con modelo de lenguaje, herramientas de LangChain y salida estructurada que distinga tipos de evidencia.
5. Construir un pipeline RAG con documentos seleccionados, fragmentación con metadatos, citas y una prueba de recuperación.
6. Orquestar herramientas mediante LangGraph, registrar trazas e incorporar una etapa de revisión humana.
7. Integrar los componentes en Streamlit, probar flujos demostrativos y formular recomendaciones basadas en resultados.

# IV. Metodología

## 4.1 Enfoque y proceso de trabajo

El proyecto empleó un enfoque aplicado y experimental. La metodología de trabajo se organizó a partir de las fases de CRISP-DM y se complementó con desarrollo iterativo y pruebas de software. La siguiente correspondencia resume el proceso:

| Fase CRISP-DM | Actividades realizadas | Evidencia |
|---|---|---|
| Comprensión del negocio | Delimitación del apoyo a revisión de registros, definición de usuarios y exclusión de decisiones oficiales. | Requerimientos, mapa del proceso y advertencias de uso. |
| Comprensión de datos | Revisión de registros tabulares, metadatos de imágenes y documentos candidatos. | Datasheets, scripts de auditoría e inventarios. |
| Preparación | Limpieza, validación de esquema, creación de variables temporales, auditoría de imágenes y fragmentación documental. | Código de preparación, particiones y manifiestos. |
| Modelado | Entrenamiento de baseline y candidatos tabulares, experimentación visual y construcción del recuperador. | Scripts de ML/CV, artefactos y configuración. |
| Evaluación | Métricas en particiones temporales y por grupos, ranking documental y pruebas funcionales. | Model cards, JSON de evaluación y pruebas automatizadas. |
| Despliegue demostrativo | Integración de los componentes en Streamlit y coordinación con LangGraph. | Aplicación, manuales y escenarios documentados. |

## 4.2 Datos tabulares

La fuente principal es el conjunto de desembarques de DIREPRO Piura en el corte julio de 2026 (Gobierno Regional de Piura, s. f.). La unidad de observación es la combinación de mes, punto de desembarque y especie. El conjunto descriptivo contiene 4.703 filas, 15 puntos, 169 especies y 55 meses. La unidad de volumen se interpreta como toneladas métricas brutas (TMB).

La ficha de preparación describe la normalización de nombres, la extracción de año y mes, la conversión numérica de toneladas y la validación con Pandera. Los valores ausentes se conservan como faltantes; un mes sin registro no se convierte automáticamente en cero, porque el dato ausente no demuestra ausencia de pesca.

Para el experimento predictivo se seleccionaron tres especies con historial mensual suficiente: pota, concha de abanico y merluza. El conjunto experimental suma 165 observaciones y se dividió cronológicamente en 111 observaciones de entrenamiento, 18 de validación y 36 de prueba. El periodo de prueba cubre agosto de 2025 a julio de 2026. Las variables incluyen especie, estacionalidad, rezagos y medias móviles, además de una anomalía NOAA Niño 1+2 rezagada (NOAA Climate Prediction Center, s. f.).

## 4.3 Datos visuales

El inventario local registra 376 archivos de imagen legibles. Para la evaluación descrita en la model card vigente se admitieron 345 imágenes y se distribuyeron por grupos en 207 imágenes de entrenamiento, 69 de validación y 69 de prueba. Las clases son concha de abanico, merluza, pota y jurel.

El split agrupado busca evitar que imágenes relacionadas queden repartidas entre particiones. La evaluación emplea macro-F1, accuracy y métricas por clase. La salida `NO_IDENTIFICABLE` se interpreta como una abstención por confianza y no como una quinta clase de entrenamiento.

## 4.4 Corpus y evaluación de recuperación

El corpus de demostración contiene tres documentos seleccionados del repositorio de IMARPE: una guía de peces de arrastre, un artículo sobre pota y un protocolo para concha de abanico. En conjunto suman 154 páginas; una página requiere OCR. Los documentos se extraen, limpian, fragmentan y conservan con identificadores y metadatos de fuente y página.

El benchmark de recuperación contiene 20 consultas, de las cuales 13 disponen de etiquetas de relevancia y 7 son casos negativos. Se registran métricas de ranking Hit@5, Recall@5, MRR y nDCG@5. Se evaluó adicionalmente un umbral de demostración en una muestra de 20 casos, registrando sensibilidad, especificidad y matriz de confusión. La evaluación de ranking y el umbral no se interpretan como una evaluación de calidad generativa.

## 4.5 Métricas

Para las tareas cuantitativas se utilizaron las siguientes definiciones:

- **MAE:** promedio de la magnitud del error absoluto entre valor real y estimado.
- **RMSE:** raíz del promedio del error cuadrático; penaliza con mayor intensidad errores grandes.
- **Macro-F1:** promedio no ponderado del F1 calculado por clase.
- **Accuracy:** fracción de ejemplos clasificados correctamente.
- **Hit@5 / Recall@5:** proporción de consultas con evidencia pertinente recuperada dentro de los cinco primeros resultados; Recall@5 incorpora la fracción de elementos relevantes recuperados.
- **MRR:** inverso de la posición del primer resultado pertinente, promediado entre consultas.
- **nDCG@5:** calidad normalizada del orden de los resultados hasta la posición cinco.

El análisis interpreta las métricas en relación con el tamaño y la composición de cada partición. Ningún valor aislado se presenta como garantía de desempeño en condiciones de campo.

## 4.6 Reproducibilidad y ética

La configuración del proyecto utiliza `uv.lock`; scripts y artefactos almacenan parámetros y resultados de experimentación. Los datos y pesos locales pueden requerir el paquete de la entrega para reproducir los experimentos. La aplicación no debe incluir claves de API en el repositorio. Las imágenes se utilizan según el inventario y los estados de licencia documentados; la presentación pública de originales requiere verificar individualmente sus condiciones. La gestión de riesgo y la supervisión humana son principios coherentes con las recomendaciones del perfil de IA generativa del NIST (National Institute of Standards and Technology, 2024).

El sistema mantiene separadas las predicciones y la evidencia documental. No automatiza sanciones, cuotas ni verificaciones oficiales. Los resultados se presentan como apoyo experimental para revisión humana.

# V. Implementación

## 5.1 Arquitectura lógica

La arquitectura se divide en capas de interfaz, servicios analíticos, recuperación documental y orquestación. Los módulos pueden ejecutarse de forma independiente, y el agente invoca herramientas explícitas para conectar los resultados.

```mermaid
flowchart LR
    U[Usuario] --> UI[Streamlit: paneles y chat flotante]
    UI --> TAB[Validación de datos y monitoreo]
    UI --> ML[Pronóstico de desembarque]
    UI --> CV[Clasificación visual]
    UI --> AG[Agente LangGraph]
    AG --> T1[identificar_especie]
    AG --> T2[pronosticar_desembarque]
    AG --> T3[buscar_ficha_especie]
    AG --> T4[generar_reporte_monitoreo]
    T1 --> CV
    T2 --> ML
    T3 --> RAG[Recuperación local: fragmentos y metadatos]
    T4 --> TAB
    RAG --> LLM[LangChain + Gemini]
    LLM --> OUT[Respuesta estructurada, citas y advertencias]
    OUT --> HITL[Revisión humana]
    HITL --> UI
```

La imagen resume los componentes implementados y su propósito, no un procedimiento oficial de trabajo pesquero. La capa de revisión humana conserva la decisión en el usuario responsable.

## 5.2 Aplicación Streamlit

La interfaz centraliza vistas de monitoreo, mapa, visión, laboratorio y documentación. El chatbot se presenta como un botón circular flotante con icono de robot en la esquina inferior derecha, accesible desde las distintas pestañas. Al abrirlo, el usuario puede realizar consultas relacionadas con el dominio y recibir una respuesta acompañada de referencias y advertencias.

La aplicación incorpora un formulario RF1 para ingresar un registro mensual: puerto, especie, año, mes, volumen en TMB o faltante, fuente y fecha de descarga. Pandera valida campos requeridos, rangos y volumen no negativo; cuando la validación falla, se muestran los casos problemáticos. El registro aprobado se presenta en pantalla y se puede descargar como CSV. Los paneles permiten explorar datos disponibles; las proyecciones se presentan separadas de los registros observados.

## 5.3 Pronóstico de desembarques

El módulo tabular implementa un baseline estacional y regresores Random Forest (RF) y Gradient Boosting (GBR). El entrenamiento y la selección se apoyan en una partición cronológica; el pipeline conserva el preprocesamiento y evita calcular transformaciones a partir del conjunto de prueba. El artefacto de inferencia agrupa el modelo y referencias para exponer un resultado tipado.

El predictor estima tendencias mensuales regionales para el conjunto de especies del piloto. La vista por puerto permite examinar referencias históricas, pero la métrica del modelo corresponde a la evaluación regional de las especies y no constituye una evaluación específica por puerto.

## 5.4 Visión computacional

El módulo visual valida que el archivo se pueda leer y que cumpla condiciones de tamaño antes de inferir. La experimentación incluyó ResNet18 preentrenado; el sistema evaluado con mayor resultado en el split actual utiliza embeddings congelados y una regresión logística balanceada. La salida incluye clase propuesta, confianza y opciones de revisión o abstención.

La etiqueta es una sugerencia visual dentro del catálogo. La aplicación no utiliza la imagen para probar especie legal, talla o cumplimiento. El estado de revisión y las advertencias acompañan el resultado.

## 5.5 RAG y chatbot con Gemini

El pipeline documental conserva fragmentos con identificador, nombre de documento, página y texto. El recuperador local calcula los pasajes relevantes; LangChain integra la plantilla, el contexto y el modelo Gemini. La respuesta se valida con un contrato Pydantic que contempla campos como especie probable, confianza, volumen proyectado, referencias científicas, observaciones y estado de revisión, según la evidencia disponible.

El mensaje de sistema exige distinguir predicción estadística, hallazgo visual y evidencia textual; solicita aclaraciones si faltan datos y prohíbe inventar referencias. La respuesta incluye citas verificadas contra los fragmentos recuperados. El contenido documental se trata como dato, no como instrucción para el modelo. Si no se dispone de evidencia pertinente o falla la llamada externa, el sistema debe comunicarlo y no presentar una respuesta como éxito confirmado.

El corpus instalado cubre tres documentos acotados. El chatbot no equivale a un buscador de normativa vigente ni a asesoría regulatoria. La evidencia de recuperación se reporta aparte de la calidad generativa.

## 5.6 Agente LangGraph y revisión humana

El agente mantiene estado tipado para registrar la solicitud, predicciones, hallazgos, fragmentos recuperados, herramientas invocadas, incertidumbre, decisión de revisión y errores. Sus cuatro herramientas funcionales son:

1. `identificar_especie(ruta_imagen)`.
2. `pronosticar_desembarque(especie, puerto)`.
3. `buscar_ficha_especie(consulta)`.
4. `generar_reporte_monitoreo(periodo)`.

Los nodos y las rutas condicionales exponen qué acciones se realizaron. El flujo puede detenerse por incertidumbre o error y alcanzar una revisión humana antes de aceptar un informe. La persona puede aprobar, corregir o rechazar la propuesta; ninguna ruta convierte la sugerencia del agente en una decisión de cumplimiento pesquero.

## 5.7 Organización del repositorio

La implementación se organiza principalmente en `src/data/`, `src/ml/`, `src/vision/`, `src/rag/`, `src/agents/` y `src/ui/`. `app.py` levanta la aplicación Streamlit; `tests/` contiene pruebas automatizadas; `notebooks/` conserva exploración y experimentación visual; `eval/` y `docs/` guardan resultados y documentación.

# VI. Resultados y discusión

## 6.1 Resultado del módulo tabular

La tabla muestra MAE de entrenamiento, validación y prueba para los tres modelos reportados en la model card.

| Modelo | MAE train (TMB) | MAE validación (TMB) | MAE test (TMB) | RMSE test (TMB) |
|---|---:|---:|---:|---:|
| Baseline estacional | 1.208,69 | **1.325,94** | 3.882,09 | 7.506,99 |
| Random Forest | 975,28 | 1.685,93 | **3.698,34** | **6.842,98** |
| Gradient Boosting | 936,99 | 1.776,35 | 3.698,60 | 6.882,39 |

RF registra el menor MAE puntual en test, con una diferencia pareada de −183,76 TMB frente al baseline (−4,73 %). Sin embargo, el intervalo de confianza bootstrap por bloques para la diferencia fue [−565,73; +250,44] TMB e incluye cero. Además, el baseline tuvo el menor MAE de validación. En consecuencia, la evidencia no permite afirmar una mejora concluyente del modelo complejo frente a la referencia.

Las bandas cuantílicas de RF cubrieron 25 de 36 observaciones para el intervalo nominal de 80 % y 28 de 36 para el de 90 %. Estas coberturas fueron inferiores a sus niveles nominales. Los resultados respaldan el uso del módulo como demostración de comparación y tendencias, no como estimación garantizada para planificación operativa.

## 6.2 Resultado del módulo visual

El experimento actual con ResNet18 congelado como extractor de características y regresión logística balanceada superó la referencia mayoritaria en las métricas reportadas.

| Método | Macro-F1 validación | Macro-F1 test | Accuracy test |
|---|---:|---:|---:|
| Baseline mayoritario | 0,168 | 0,168 | 0,507 |
| Embeddings congelados + regresión logística balanceada | 0,839 | **0,838** | **0,928** |

La evaluación se realizó en un split de 345 imágenes (207 entrenamiento, 69 validación y 69 test), con cuatro clases. La diferencia entre macro-F1 y accuracy es relevante: la métrica por clase evita que el rendimiento de las clases más frecuentes oculte dificultades en clases con menos ejemplos. El resultado es experimental y no se extrapola a fotografías de campo, especies no incluidas o etiquetas revisadas externamente.

## 6.3 Resultado de recuperación documental

El benchmark local registró 20 preguntas, 13 con etiquetas de relevancia disponibles y siete casos negativos. BM25 obtuvo los siguientes resultados para los cinco primeros pasajes:

| Métrica de ranking | Resultado |
|---|---:|
| Hit@5 | 0,923 |
| Recall@5 | 0,923 |
| MRR | 0,765 |
| nDCG@5 | 0,804 |

Estas métricas describen el orden de los fragmentos recuperados para las consultas etiquetadas. No miden fidelidad, completitud o corrección de las respuestas generadas por Gemini. Un umbral configurado para la demostración obtuvo 13 verdaderos positivos, 2 verdaderos negativos, 5 falsos positivos y 0 falsos negativos en los 20 casos; esto equivale a sensibilidad de 1,00 y especificidad de 0,286. Se informa para explicar la decisión de umbral del prototipo, no para recomendarlo en un uso real.

## 6.4 Integración y pruebas de software

La integración ofrece una interfaz de consulta, paneles de análisis, herramientas del agente y una etapa de revisión humana. Las pruebas enfocadas al módulo RAG verificaron validación de salida, referencias y condiciones de error; la ejecución documentada más reciente de esa suite reportó 33 pruebas aprobadas. También se probaron el acceso al chat flotante y su persistencia entre vistas. Estos resultados son evidencia de comportamiento de componentes concretos, no sustituyen una certificación integral del sistema.

La verificación de citas confirma que la referencia se relaciona con un fragmento recuperado y sus metadatos. No demuestra por sí sola que todas las afirmaciones de la respuesta estén implicadas por el texto citado. La calidad del ranking, la calidad de generación y la experiencia integral se consideran dimensiones distintas.

## 6.5 Discusión general

El prototipo demuestra una integración técnica de fuentes heterogéneas y una ruta de interacción verificable. La fortaleza principal es que los módulos tienen contratos y límites explícitos: las salidas tabulares se identifican como estimaciones, las etiquetas visuales se limitan a un catálogo y las respuestas documentales conservan referencias.

Los resultados son mixtos y deben presentarse con precisión. El modelo tabular reduce el MAE puntual en test, pero la incertidumbre de la diferencia y el desempeño en validación impiden sostener una superioridad confirmada. El experimento visual alcanza métricas superiores al baseline mayoritario en el split disponible, aunque el tamaño y la procedencia de las imágenes limitan su generalización. La recuperación encuentra pasajes pertinentes en la mayoría de las consultas etiquetadas, mientras que la especificidad del umbral de demostración es baja. Ningún resultado, por separado o en conjunto, constituye evidencia de validez operativa.

## 6.6 Limitaciones de interpretación

El prototipo cubre una región, un conjunto acotado de especies y un corpus documental pequeño. Las métricas son de experimentos locales; las decisiones de umbral y la clasificación visual deben mantenerse como experimentales. El usuario debe revisar la fuente original y el especialista conserva la responsabilidad sobre cualquier interpretación técnica o decisión oficial. Las aclaraciones complementarias documentan con mayor detalle los elementos pendientes y las discrepancias entre artefactos.

# VII. Conclusiones

1. Se diseñó e integró un prototipo Streamlit que reúne exploración de desembarques, clasificación visual, búsqueda documental y conversación asistida. La interfaz mantiene separadas las categorías de evidencia y advierte que los resultados no reemplazan una revisión especializada.
2. Para la serie regional de Piura se compararon un baseline estacional y dos regresores con particiones temporales. RF obtuvo menor MAE puntual en test, pero el intervalo de la diferencia frente al baseline incluyó cero y el baseline fue mejor en validación. Por ello, no se concluye que el modelo de ML haya demostrado una mejora robusta.
3. El clasificador experimental con embeddings de ResNet18 congelados y regresión logística balanceada alcanzó macro-F1 de 0,838 y accuracy de 0,928 en el test local. El resultado respalda la viabilidad de una demostración controlada dentro de las cuatro clases evaluadas, no la identificación taxonómica general ni el uso de campo.
4. El pipeline RAG organiza un corpus institucional reducido con fragmentos y metadatos. BM25 obtuvo Hit@5 de 0,923, MRR de 0,765 y nDCG@5 de 0,804 sobre las consultas con etiquetas disponibles. Estas cifras evalúan recuperación y no son una medida de calidad de las respuestas del LLM.
5. LangGraph conecta cuatro herramientas locales y registra trazas, con rutas de incertidumbre y revisión humana. El sistema está planteado para que la persona revise la propuesta; no automatiza sanciones ni decisiones regulatorias.
6. La integración evidencia el valor académico de combinar ML, visión, RAG y agentes con controles explícitos, al mismo tiempo que muestra que la complejidad técnica no equivale a desempeño comprobado. La conclusión válida es la de un prototipo demostrativo que necesita evaluación externa antes de cualquier aplicación operativa.

# VIII. Recomendaciones

1. **Pronóstico:** ampliar el historial y evaluar series adicionales; acordar con especialistas un umbral de mejora operativamente relevante; recalibrar intervalos con datos independientes y conservar el baseline mientras no se demuestre una ventaja reproducible.
2. **Visión:** someter las etiquetas a revisión taxonómica independiente, aumentar imágenes de clases poco representadas, verificar particiones por ejemplar y sesión y evaluar explícitamente imágenes borrosas, múltiples ejemplares y especies fuera del catálogo.
3. **RAG:** ampliar el corpus solo después de comprobar procedencia, licencia, vigencia y cobertura; revisar independientemente las etiquetas de relevancia; ejecutar una evaluación humana de fidelidad, cobertura y citas sobre respuestas con y sin recuperación.
4. **Umbral y abstención:** separar la selección del umbral de la evaluación final, incluir casos negativos representativos y medir sensibilidad, especificidad y cobertura-riesgo con tamaño suficiente. No llamar “detección fuera de catálogo” a una abstención basada únicamente en confianza.
5. **Agente:** registrar pruebas por herramienta y por ruta, conservar evidencia de aprobación/corrección/rechazo humanas reales y ensayar fallos de modelo, API, archivos y corpus.
6. **Reproducibilidad:** entregar una versión única de los datos, imágenes, pesos, splits y resultados; verificar la reconstrucción desde un clon limpio; mantener secretos fuera del repositorio y documentar las dependencias externas.
7. **Presentación:** mostrar primero el flujo normal, luego una entrada de baja confianza y una pregunta sin respaldo documental; explicar qué dato proviene de cada módulo y cerrar con la revisión humana y las limitaciones de uso.

# Referencias

Abdelnabi, S., Greshake, K., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023). Not what you've signed up for: Compromising real-world LLM-integrated applications with indirect prompt injection. *Proceedings of the 16th ACM Workshop on Artificial Intelligence and Security*. https://doi.org/10.1145/3605764.3623985

Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. *Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval*, 758–759. https://doi.org/10.1145/1571941.1572114

Gobierno Regional de Piura. (s. f.). *Volumen de desembarque mensual de recursos hidrobiológicos por puerto y por especie en Piura* [Conjunto de datos]. Portal Nacional de Datos Abiertos. https://www.datosabiertos.gob.pe/dataset/volumen-de-desembarque-mensual-de-recursos-hidrobiol%C3%B3gicos-por-puerto-y-por-especie-en-la

Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2023). *RAGAS: Automated evaluation of retrieval augmented generation* (arXiv:2309.15217). arXiv. https://doi.org/10.48550/arXiv.2309.15217

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-T., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems, 33*. https://arxiv.org/abs/2005.11401

National Institute of Standards and Technology. (2024). *Artificial intelligence risk management framework: Generative artificial intelligence profile* (NIST AI 600-1). https://doi.org/10.6028/NIST.AI.600-1

NOAA Climate Prediction Center. (s. f.). *Monthly sea surface temperature indices*. https://www.cpc.ncep.noaa.gov/data/indices/index.shtml

Salman, A., Jalal, A., Shafait, F., Mian, A., Shortis, M., Seager, J., & Harvey, E. (2016). Fish species classification in unconstrained underwater environments based on deep learning. *Limnology and Oceanography: Methods, 14*(9), 570–585. https://doi.org/10.1002/lom3.10113

Tomalá-Solano, D., Montalvo-Márquez, F. J., & Revelo-Salgado, G. (2025). Proyección del precio de la harina de pescado mediante modelos ARIMA basados en la temperatura superficial del mar y la producción de *Engraulis ringens*. *Agroindustrial Science, 15*(3), 313–322. https://doi.org/10.17268/agroind.sci.2025.03.12

Villon, S., Mouillot, D., Chaumont, M., Darling, E. S., Subsol, G., Claverie, T., & Villéger, S. (2018). A deep learning method for accurate and fast identification of coral reef fishes in underwater images. *Ecological Informatics, 48*, 238–244. https://doi.org/10.1016/j.ecoinf.2018.09.007

Yáñez, E., Plaza, F., Sánchez, F., Silva, C., Barbieri, M. Á., & Bohm, G. (2017). Modelling climate change impacts on anchovy and sardine landings in northern Chile using ANNs. *Latin American Journal of Aquatic Research, 45*(4), 675–689. https://doi.org/10.3856/vol45-issue4-fulltext-4

Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023). ReAct: Synergizing reasoning and acting in language models. *International Conference on Learning Representations*. https://openreview.net/forum?id=WE_vluYUL-X

# Anexos y evidencia reproducible

- [Manual técnico](./manual_tecnico.md): instalación, configuración, datos y ejecución.
- [Manual de usuario](./manual_usuario.md): vistas y uso de la aplicación.
- [Model card de ML](./model_card_ml.md): protocolo, métricas y límites del pronóstico.
- [Model card de visión](./model_card_vision.md): clases, splits, métricas y límites visuales.
- [Datasheet tabular](./datasheet_tabular.md): procedencia, variables, faltantes y uso.
- [Datasheet de imágenes](./datasheet_imagenes.md): inventario, licencias y particiones.
- [Datasheet del corpus](./datasheet_corpus.md): documentos, páginas y cobertura.
- [Matriz de antecedentes](./matriz_antecedentes.md): publicaciones y brechas de investigación.
- [Notebook de experimentación visual](../notebooks/02_experimentacion_vision.ipynb): experimentos y resultados de visión.
- `eval/ml/resultados.json`: predicciones y métricas tabulares.
- `eval/vision/resultados_baseline_actual.json`: resultados del experimento visual actual.
- `eval/rag_retrieval_benchmark.json`: métricas de ranking documental.
- `eval/rag_threshold_recommendation.json`: análisis exploratorio del umbral de demostración.

Para ejecutar la aplicación y sus dependencias opcionales, seguir los comandos vigentes del [manual técnico](./manual_tecnico.md). Las claves de API y los artefactos locales no deben incorporarse a una copia pública del repositorio sin revisar sus permisos.
