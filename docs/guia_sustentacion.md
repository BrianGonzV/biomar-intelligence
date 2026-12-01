# Guía de sustentación y demostración

Guía práctica para presentar BioMar con resultados observables y sin afirmar
capacidades que no forman parte del prototipo final. La rúbrica solicita una
integración de ML, visión, RAG, chatbot y agente; por decisión de alcance, esta
versión conserva la recuperación RAG y el agente, pero no incluye generación con
LLM ni gestión DVC.

## 1. Mensaje central

> BioMar Intelligence es un prototipo académico que integra análisis de
> desembarques, clasificación visual experimental y búsqueda de evidencia
> científica local. LangGraph conecta cuatro herramientas y pausa para revisión
> humana antes de generar un informe. La aplicación presenta resultados con sus
> límites; no toma decisiones pesqueras oficiales.

Explica el beneficio como apoyo a la revisión y exploración, no como sustituto
de especialistas. Distingue siempre tres salidas: pronóstico estadístico,
clasificación de imagen y pasaje documental recuperado.

## 2. Correspondencia con la rúbrica

| Aspecto | Evidencia que se puede mostrar | Estado que conviene declarar |
|---|---|---|
| Ingreso tabular (RF1) | Formulario, validación Pandera de rangos/unidades/faltantes y descarga del registro | Implementado en el prototipo |
| ML de desembarques | Baseline y dos candidatos comparados en split temporal; métricas guardadas | Implementado, con mejora modesta y test pequeño |
| Visión | Carga de foto, confianza y evidencia experimental en split agrupado | Prototipo experimental; etiquetas pendientes de revisión experta |
| RAG | Recuperación local de fragmentos con documento y página, rechazo de ciertas consultas | Recuperación implementada; **no hay chatbot generativo con LLM** |
| LangGraph | Traza de cuatro herramientas, revisión humana y exportación DOCX aprobada | Implementado y observable |
| Reproducibilidad de archivos grandes | Paquete de datos local descargable y pasos manuales | **No hay DVC ni recuperación automática** |
| Tres escenarios de feria | Visión, pronóstico y consulta documental/reporte | Se pueden demostrar con archivos locales disponibles |

La parte de chatbot generativo solicitada por la rúbrica queda incompleta por
decisión explícita de recortar una función no lista. No la presentes como
implementada: describe la búsqueda documental como un componente RAG de
recuperación y cita. DVC también se retiró; el paquete local sirve para esta
demostración, pero no ofrece sincronización automática ni garantiza que un clon
limpio contenga todos los artefactos.

## 3. Preparación técnica

Antes de exponer:

1. Instala el entorno desde la raíz:

   ```powershell
   uv sync --locked --extra rag --extra corpus --extra vision --group dev
   ```

2. Descarga el paquete de datos de la
   [entrega del repositorio](https://github.com/BrianGonzV/biomar-intelligence/releases/tag/datos-piura-2026-07)
   y extráelo desde la raíz del proyecto. No se descargan datos ni pesos al
   iniciar la app.
3. Si no existe el agregado local, confirma la presencia del Parquet procesado y
   ejecuta:

   ```powershell
   uv run python -m src.data.monitoreo
   ```

   Si el Parquet procesado tampoco existe, prepara primero el CSV autorizado
   con `uv run python -m src.data.ingest_tabular`.
4. Comprueba el corpus y el checkpoint de visión local. Prueba los flujos antes
   de la presentación y ejecuta `uv run pytest -q`.
5. Inicia Streamlit:

   ```powershell
   uv run streamlit run app.py --server.address 127.0.0.1
   ```

   En la feria usa solo datos e imágenes autorizados. Ten preparada una imagen
   de prueba y una captura de respaldo; no uses una respuesta o decisión humana
   simulada como si fuera real.

## 4. Guion de video de respaldo (4:30–5:00)

La rúbrica pide un video de 3–5 minutos. Graba una toma continua si es posible;
si hay cortes, indícalos y no ocultes resultados fallidos.

| Tiempo | Qué mostrar y decir |
|---|---|
| 0:00–0:30 | Presenta el problema y el alcance: apoyo a revisión de registros de Piura, con pronóstico, visión y evidencia documental. Aclara que es un prototipo académico. |
| 0:30–1:05 | Muestra RF1: ingresa un registro con unidad, campo faltante permitido y validación; descarga el resultado. |
| 1:05–1:45 | Muestra desembarques y pronóstico. Explica que la estimación es regional y que el puerto aporta una referencia histórica, no una predicción portuaria. |
| 1:45–2:25 | Carga una foto de prueba autorizada. Muestra la especie propuesta, confianza y advertencias; no la llames identificación taxonómica confirmada. |
| 2:25–3:35 | Ejecuta el agente multimodal. Enseña la traza de identificación, pronóstico, monitoreo y recuperación; abre el documento/página y revisa incertidumbres. |
| 3:35–4:15 | Registra una decisión humana real (aprobar, corregir o rechazar). Si se aprueba, muestra el DOCX generado y sus evidencias. |
| 4:15–4:50 | Presenta resultados y límites: el fine-tuning no superó el baseline visual; el umbral RAG sigue siendo de demo; no hay LLM ni DVC. |

## 5. Recorrido de demostración en vivo

### Escenario 1 — fotografía

1. Abre **Visión** o el **Agente multimodal** y carga una imagen del conjunto
   permitido.
2. Explica las cuatro salidas posibles del piloto, la confianza y la abstención.
3. Muestra advertencias y, si está disponible, Grad-CAM como visualización
   exploratoria, no como prueba de causalidad o confirmación taxonómica.

### Escenario 2 — puerto y mes

1. Selecciona especie, mes y puerto en **Pronóstico**.
2. Compara proyección regional, baseline e intervalos.
3. Aclara que el puerto se usa para consultar referencia histórica; el modelo
   estima Piura a nivel regional. Señala la incertidumbre y las limitaciones de
   los datos retrospectivos.

### Escenario 3 — ficha, agente e informe

1. Ejecuta el agente con foto y mes; añade una consulta documental si aporta
   contexto.
2. Explica que el grafo invoca herramientas reales y expone la traza; no es una
   secuencia de texto simulada.
3. Inspecciona los pasajes recuperados, su fuente y página. El sistema no
   redacta una respuesta LLM.
4. Realiza una revisión humana real. Solo al aprobar se habilita el informe
   DOCX; corregir la especie vuelve a ejecutar los cálculos.

Si no hay documento pertinente, muestra la abstención o los candidatos como
no aprobados. No fuerces una respuesta ni consultes vigencia, legalidad o
sanciones.

## 6. Resultados que sí se pueden defender

### Pronóstico tabular

- Se usaron 111 filas de entrenamiento, 18 de validación y 36 de test, con
  separación temporal.
- MAE de validación: baseline **1.325,94 TMB**, RF **1.685,93 TMB** y GBR
  **1.776,35 TMB**.
- MAE de test: baseline **3.882,09 TMB**, RF **3.698,34 TMB** y GBR
  **3.698,60 TMB**. La diferencia RF–baseline fue −183,76 TMB, con IC bootstrap
  del 95 % de −565,73 a +250,44; el intervalo incluye cero.
- Las bandas de 80 % y 90 % cubrieron 25/36 y 28/36 observaciones. No son una
  garantía de cobertura futura.

### Visión

- El split actual agrupa por ejemplar/sesión: 207 train, 69 validation y 69
  test; 345 imágenes son elegibles bajo la política experimental.
- ResNet18 con embeddings congelados y regresión logística obtuvo macro-F1
  **0,839** en validation y **0,838** en test (accuracy de test **0,928**).
- El candidato ResNet18 fine-tuned obtuvo macro-F1 **0,665** en validation y
  **0,757** en test. No se seleccionó frente al baseline.
- El checkpoint que carga la interfaz tiene una evaluación histórica distinta.
  No mezcles sus cifras con las del split actual. `NO_IDENTIFICABLE` es rechazo
  por confianza, no una clase entrenada ni un detector OOD validado.

### RAG y agente

- El umbral BM25 está marcado como `demo`, no aprobado como umbral de
  producción. El benchmark acepta 13/13 preguntas con soporte, pero rechaza
  solo 2/7 casos sin soporte; las otras cinco consultas negativas pasan el
  corte. Además, las etiquetas no tienen verificación independiente.
- El grafo integra identificación visual, pronóstico, monitoreo y recuperación
  documental; la revisión humana controla la generación del informe.
- Una cita localiza el fragmento, documento y página; no demuestra por sí sola
  que una conclusión esté implicada semánticamente por la fuente.

## 7. Preguntas probables

**¿Por qué no hay chatbot con LLM si aparece en la rúbrica?**  
Se recortó la generación porque no estaba lista para una demo fiable. El
prototipo conserva recuperación local con fuente y página; por tanto, el
requisito de chatbot generativo queda parcial y no se afirma lo contrario.

**¿Por qué retiraron DVC?**  
Para reducir una parte no operativa en la presentación. Los archivos grandes se
preparan con el paquete local descargable, pero se reconoce que no hay
recuperación automática ni trazabilidad remota de artefactos.

**¿El fine-tuning mejoró la visión?**  
No. En validation, el modelo de embeddings congelados fue mejor; por eso el
candidato fine-tuned no se seleccionó. La comparación usa un conjunto pequeño y
etiquetas pendientes de revisión experta.

**¿Cómo reconoce especies fuera del catálogo?**  
No se ha medido con un conjunto OOD independiente. El sistema puede abstenerse
por baja confianza, pero no se presenta esa regla como detección fiable de
especies desconocidas.

**¿El RAG evita todas las respuestas incorrectas?**  
No. El benchmark muestra falsos aceptados entre preguntas sin soporte, y las
etiquetas necesitan revisión. Por eso se muestran pasajes para inspección y se
requiere juicio humano.

**¿Cómo demuestran que el agente usa herramientas?**  
Se muestra la traza con los nombres y estados de las cuatro herramientas. Las
pruebas automatizadas validan llamadas, corrección con recálculo, revisión
obligatoria y bloqueo del informe cuando no hay aprobación.

**¿El pronóstico es para el puerto seleccionado?**  
No. La proyección es regional para Piura; el puerto permite consultar referencias
históricas, no producir una predicción local.

## 8. Evita estas afirmaciones

- “El chatbot LLM ya está integrado” o “el RAG redacta respuestas”.
- “El umbral RAG está validado” o “el sistema rechaza todas las preguntas sin
  soporte”.
- “`NO_IDENTIFICABLE` detecta especies fuera de catálogo”.
- “El transfer learning superó el baseline”.
- “El pronóstico es operativo”, “predice el desembarque del puerto” o “sirve
  para fiscalizar”.
- “Los datos y modelos se recuperan automáticamente con DVC”.
- “Una aprobación automática de prueba equivale a revisión de especialista”.

Para respaldar cualquier cifra, abre las model cards, los JSON de evaluación y
la traza de la propia ejecución; no uses resultados de particiones distintas
como si fueran una única comparación.
