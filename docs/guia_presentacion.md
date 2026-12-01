# Guía de presentación y demostración de BioMar Intelligence

Guía práctica para exponer el prototipo y probar sus pestañas con valores concretos. Los resultados previstos se basan en los artefactos locales de evaluación; pueden variar si cambia el paquete de datos, el modelo, la configuración RAG o la disponibilidad de Gemini.

## 1. Objetivo de la demostración

Enseñar un recorrido corto que deje claro:

1. Qué problema aborda BioMar y qué datos usa.
2. Cómo valida un registro tabular y permite explorar desembarques.
3. Cómo compara una proyección con referencias históricas.
4. Qué devuelve el módulo visual con una fotografía preparada.
5. Cómo el chatbot recupera fuentes o declara que no tiene respaldo.
6. Cómo el agente muestra herramientas, trazas e intervención humana.
7. Qué límites impiden interpretar el prototipo como una autoridad pesquera.

**Mensaje central para repetir:** “BioMar integra modelos y fuentes distintas para apoyar una revisión. Una proyección no es un dato observado, la imagen no certifica la especie y la respuesta del chatbot no reemplaza la fuente ni al especialista.”

## 2. Antes de empezar

### Comprobaciones técnicas

- Inicia la aplicación desde la raíz del proyecto:

  ```powershell
  uv run streamlit run app.py --server.address 127.0.0.1
  ```

- Si usarás el entorno virtual existente en `.venv`, actívalo y ejecuta:

  ```powershell
  .\.venv\Scripts\Activate.ps1
  streamlit run app.py --server.address 127.0.0.1
  ```

- Comprueba antes de la exposición que carga el agregado local de desembarques y que aparecen los filtros laterales.
- Abre una vez las vistas **Pronóstico**, **Visión**, **Agente multimodal** y la burbuja **🤖**. Hazlo antes de presentar para detectar un artefacto ausente o un error de API.
- Para el chatbot y la síntesis Gemini, verifica la conexión y la clave local sin mostrarla ni proyectar el archivo `.env`. Si Gemini responde con error o demora, no pierdas tiempo en vivo: usa la abstención como ejemplo de dependencia externa y continúa con las vistas locales.
- Deja **Modo kiosco** desactivado; la sesión puede reiniciarse tras inactividad.
- Evita **Reiniciar sesión** después de generar una predicción o una salida del agente que quieras mostrar.
- Ten abiertas las fotografías de prueba que ya preparaste. Usa una imagen del catálogo y conoce su etiqueta de referencia; la etiqueta real no debe inferirse a partir de la predicción del mismo modelo.
- Desactiva notificaciones del sistema y prepara una captura de respaldo de la pantalla de resultados si la red o un artefacto local falla.

### Datos de referencia de esta guía

El corte documentado de datos tabulares llega a **julio de 2026**. Las especies admitidas por el pronóstico son **POTA**, **CONCHA DE ABANICO** y **MERLUZA**. Un puerto utilizado en pruebas reproducibles es **DPA PAITA**. La corrida de Escenario 2 documentada usa **POTA**, **2025-10** y **DPA PAITA**. Esa consulta es retrospectiva, no un pronóstico futuro a la fecha de esta guía.

## 3. Orden sugerido para una exposición de 8–10 minutos

| Tiempo | Vista | Qué demostrar |
|---|---|---|
| 0:00–0:45 | Introducción | Problema, objetivo y distinción entre predicción, imagen y documento. |
| 0:45–1:45 | Ingreso tabular (RF1) | Una entrada válida, una entrada inválida y el significado de un dato faltante. |
| 1:45–2:45 | Desembarques y Mapa | Filtros compartidos, observaciones y visualización geográfica. |
| 2:45–4:15 | Pronóstico y Laboratorio ML | Una corrida conocida, baseline, intervalos y lectura prudente de métricas. |
| 4:15–5:15 | Visión y Laboratorio CV | Fotografía preparada, clase propuesta, confianza y diferencia entre modelo servido y experimento. |
| 5:15–6:30 | Chatbot flotante | Una consulta contestable y otra sin respaldo vigente; revisar la cita o abstención. |
| 6:30–8:30 | Agente multimodal | Herramientas, traza, incertidumbre y pausa para decisión humana. |
| 8:30–9:00 | Límites y ética | Uso previsto, límites y cierre. |

Si tienes menos tiempo, prioriza **Ingreso tabular**, **Escenario 2**, **Visión**, la burbuja del **Chatbot** y **Agente multimodal**. No intentes abrir todas las opciones con detalle; menciona las restantes como vistas complementarias.

## 4. Recorrido pestaña por pestaña

### 4.1 Ingreso tabular (RF1)

**Qué explicar:** el formulario usa el esquema Pandera para comprobar campos, rangos y unidades. El volumen se expresa en toneladas métricas brutas (TMB); un volumen faltante no es lo mismo que cero.

**Prueba válida sugerida:**

| Campo | Valor |
|---|---|
| Puerto o punto de desembarque | `DPA PAITA` |
| Especie | `POTA` |
| Año | `2024` |
| Mes | `Octubre` |
| Desembarque | `4.7` TMB |
| Fuente | `DIREPRO Piura` |
| Fecha de descarga | Deja la fecha por defecto |

Pulsa **Validar registro** y muestra la fila validada. El valor de 4,7 TMB corresponde al registro de monitoreo documentado para DPA Paita, octubre de 2024; en el formulario funciona como demostración de validación.

**Prueba inválida:** deja vacía la especie o el puerto y pulsa **Validar registro**. Explica que Pandera informa los campos que incumplen el esquema. Los controles de año, mes y toneladas ya limitan parte de los valores inválidos antes de enviar el formulario.

**Prueba de faltante:** marca **Volumen faltante / no reportado**, completa el resto y valida. Debe conservarse como faltante nullable, no como cero.

**Aclaración importante:** el registro validado se puede descargar como CSV, pero el formulario no lo agrega automáticamente al dataset del tablero ni al modelo.

### 4.2 Desembarques

Usa los filtros laterales compartidos:

- **Puerto:** `DPA PAITA`.
- **Especie:** `POTA`.
- **Periodo:** deja un rango amplio, por ejemplo `2022-01` a `2026-07`, para mostrar la serie histórica.

Señala un dato observado y los gráficos de evolución. Si acotas el rango a octubre de 2024, el caso documentado de DPA Paita muestra **4,7 TMB**. Explica que los meses sin reporte se mantienen como “sin dato”; no se interpretan automáticamente como desembarque cero.

### 4.3 Pronóstico

Mantén la especie `POTA`, el puerto `DPA PAITA` y fija el fin del periodo en `2025-10`. El resultado de la corrida reproducible documentada fue:

- Proyección de **7.815,94 TMB a escala regional de Piura**.
- Baseline y promedio histórico regional para octubre: **1.977,50 TMB**.
- Referencia histórica de DPA Paita para octubre: **252,71 TMB**, basada en tres observaciones.
- Intervalo nominal de 80 %: **[500,43; 10.453,01] TMB**.
- Intervalo nominal de 90 %: **[48,28; 10.453,01] TMB**.

**Cómo explicarlo:** “El valor de 7.815,94 es la estimación regional de un modelo; no es una observación de Paita. Los 252,71 TMB son una referencia histórica del puerto. Los intervalos son amplios y la mejora sobre el baseline no quedó demostrada.”

La consulta `2025-10` pertenece al periodo retrospectivo evaluado. No la presentes como una predicción futura. El modelo llega hasta un mes después del corte disponible; con los datos cortados en julio de 2026, `2026-08` es el único paso posterior que admite esta versión, no una proyección actualizada a diciembre de 2026. No hace falta usarlo si buscas una corrida documentada y comparable.

### 4.4 Laboratorio ML

Para ver métricas globales, restablece los filtros laterales a **Todos los puertos** y **Todas las especies**. Si mantienes un puerto seleccionado, la vista indica que el test es regional y no presenta métricas específicas por puerto.

Explica los valores de la evaluación registrada:

- Baseline: MAE test **3.882,09 TMB**.
- Random Forest: MAE test **3.698,34 TMB**.
- Gradient Boosting: MAE test **3.698,60 TMB**.
- El baseline fue mejor en validación y el intervalo bootstrap de la diferencia RF–baseline incluye cero.

**Frase recomendada:** “RF obtuvo un MAE puntual algo menor en el test, pero la diferencia no es concluyente. Mostramos la comparación completa, no una victoria del modelo.”

### 4.5 Mapa

Con los mismos filtros, abre **Mapa** y muestra los marcadores. Para una visualización limpia, puedes elegir `DPA PAITA` y después volver a **Todos los puertos** para recuperar el panorama regional. Si un punto no tiene coordenadas, debe permanecer como dato sin ubicación; no inventes una localización.

Explica que el mapa representa desembarques observados y ubicación disponible, no una estimación de biomasa ni una distribución completa de los recursos en el mar.

### 4.6 Escenario 2

Esta vista es una demostración guiada del caso de desembarque y puede ejecutarse sin depender de una respuesta generativa del chatbot. Usa:

- **Puerto:** `DPA PAITA`.
- **Especie:** `POTA`.
- **Mes:** `2025-10`.
- Pulsa **Ejecutar escenario**.

La traza documentada muestra llamadas de pronóstico, monitoreo, recuperación y síntesis determinista. Se observó una proyección regional de 7.815,94 TMB; la referencia histórica del puerto fue 252,71 TMB. El monitoreo para el informe de octubre de 2024 contiene 4,70 TMB. La fuente documental recuperada en esa corrida fue una ficha sobre una suspensión extractiva iniciada el 10 de septiembre de 2025; no demuestra por sí sola el estado regulatorio de octubre ni su vigencia actual.

Muestra la traza y, si el tiempo lo permite, descarga el JSON. Aclara que el test independiente registró un valor fuera de ambas bandas y que la proyección no es adecuada para decisión operativa.

### 4.7 Visión

Carga una de las imágenes de prueba que ya preparaste. El panel acepta JPG/JPEG, PNG y WebP, con límite de 20 MB.

Muestra, en este orden:

1. La imagen de entrada.
2. La especie propuesta y la confianza que informa la interfaz.
3. Las alternativas top-k, si aparecen.
4. Grad-CAM, solo si está disponible; descríbelo como atribución aproximada, no como prueba de rasgos taxonómicos.
5. La opción de descargar el resultado JSON.

**Qué decir:** “Esta es la clase propuesta por el modelo para una de las categorías del piloto. La confianza expresa el score del modelo, no una probabilidad de identificación oficial. La etiqueta final requiere revisión especializada.”

Si aparece `NO_IDENTIFICABLE`, `fuerade_catalogo`, `noevaluable` o un error, no fuerces una especie: explica que el sistema no tiene respaldo suficiente para proponer una identificación segura.

### 4.8 Laboratorio CV

Esta pestaña presenta resultados guardados, no vuelve a entrenar el modelo. Ten cuidado al citar sus métricas: la vista actual lee `eval/vision/resultados.json`, con **72 imágenes de test, accuracy 0,917 y macro-F1 0,824**. La model card y el experimento más reciente usan otro split, de 69 imágenes de test, y reportan **accuracy 0,928 y macro-F1 0,838**.

No mezcles esos resultados ni los presentes como si provinieran del mismo checkpoint o de la misma partición. Si la pantalla muestra 72 imágenes, utiliza los valores de esa pantalla y explica que existe una corrida experimental posterior documentada por separado. La interfaz carga un checkpoint histórico local; confirma el archivo real antes de afirmar qué modelo está siendo demostrado.

### 4.9 Chatbot flotante 🤖

La burbuja está fija en la esquina inferior derecha y se encuentra disponible desde todas las vistas; no es una opción separada del menú.

Antes de probar una consulta, cambia el filtro lateral de **Especie** a **Todas las especies**. El chatbot utiliza la especie seleccionada como filtro de recuperación; si dejas `POTA` seleccionado y preguntas por merluza, puedes impedir que recupere la ficha de merluza.

**Consulta con respaldo en el corpus:**

> ¿Qué nombre científico presenta la guía para la merluza peruana?

La respuesta esperada según la guía es *Merluccius gayi peruanus*, con una cita localizable en la página 49. Si aparecen fragmentos aprobados, abre la cita y señala documento, página y texto recuperado. La verificación de cita no demuestra por sí sola que toda la respuesta sea correcta: contrástala con el PDF.

**Consulta que debe abstenerse:**

> ¿Qué norma pesquera está vigente hoy para la pota?

El corpus no contiene una norma vigente verificada; el comportamiento apropiado es declarar que no puede determinarlo y remitir a una fuente oficial. No conviertas una ficha científica ni una medida antigua en evidencia de vigencia actual.

**Estado real del umbral:** la configuración está marcada como `demo` y las etiquetas no cuentan con verificación independiente. En ejecuciones recientes, algunas consultas de prueba terminaron en abstención por umbral no aprobado. Si el chatbot no muestra citas aprobadas, explica esa abstención; no digas que la pregunta quedó respondida ni presentes un pasaje candidato como evidencia confirmada.

**Si falla Gemini:** explica brevemente que el modelo depende de un servicio externo y continúa con la respuesta de abstención o con la vista determinista **Escenario 2**. No muestres la API key ni intentes arreglar el entorno frente al público.

### 4.10 Agente multimodal

Esta vista permite elegir tres flujos: **Escenario 1 — visión**, **Escenario 2 — pronóstico** y **Escenario 3 — multimodal**. El agente enseña resultados de herramientas, incertidumbres, errores, traza y la pausa de revisión humana.

#### Opción recomendada: Escenario 2 — pronóstico

- **Especie:** `POTA`.
- **Mes:** `2025-10`.
- **Puerto:** `DPA PAITA`.
- **Consulta opcional:** `¿Qué evidencia documental respalda la consulta?`
- Pulsa **Ejecutar flujo**.

Explica que el agente ejecuta pronóstico regional, monitoreo y recuperación. En la evidencia local, la corrida llegó a la pausa HITL en aproximadamente 14 segundos, pero Gemini no se usó en esa corrida; la duración real puede variar. Si la pantalla no tiene un pasaje aprobado, el agente debe explicitarlo y no inventar una cita.

#### Opción adicional: Escenario 3 — multimodal

- Sube una de tus imágenes de prueba con etiqueta conocida.
- **Mes:** `2025-10`.
- **Puerto:** `DPA PAITA`.
- **Consulta:** `Ficha científica de concha de abanico y sus características biológicas` si la imagen elegida es de concha; adapta la pregunta a la especie real de tu fotografía.
- Pulsa **Ejecutar flujo** y revisa cada salida antes de decidir.

Una fotografía de concha puede producir una clase visual, pero concha de abanico está fuera de las tres especies del pronóstico regional; por eso el pronóstico puede devolver `sin_historial`. El monitoreo también puede mostrar ausencia de datos para el periodo. Estos estados no son fallos que debas ocultar: sirven para explicar que cada módulo tiene cobertura distinta.

En la pausa humana, muestra las opciones **Aprobar**, **Corregir especie y recalcular** o **Rechazar**. No pulses aprobar solo para obtener un archivo: decide únicamente tras revisar los resultados, registra una nota honesta y no lo llames aprobación de un especialista si eres tú quien realiza la demostración. Si el caso no está suficientemente respaldado, déjalo pendiente o recházalo.

## 5. Qué decir al explicar las métricas

### Pronóstico

> “El modelo trabaja con datos de Piura y el objetivo es estimar el desembarque del siguiente mes para especies con historial. En test, RF tiene menor MAE puntual que el baseline, pero la diferencia estadística no es concluyente. Los intervalos también son amplios y no alcanzan su cobertura nominal.”

### Visión

> “El clasificador opera con cuatro clases del piloto. La métrica se obtuvo en un conjunto separado, pero las etiquetas no han recibido una validación taxonómica independiente completa. Por eso la salida se considera preliminar.”

### RAG y chatbot

> “El recuperador se evalúa por el orden de fragmentos para consultas anotadas. Eso no es lo mismo que medir si Gemini redacta respuestas correctas. El umbral actual es solo de demostración y el chatbot debe abstenerse cuando no hay una fuente aprobada.”

### Agente

> “LangGraph conecta herramientas reales y registra la traza. La revisión humana es un punto de control, no una formalidad: aceptar una sugerencia sigue siendo responsabilidad de la persona.”

## 6. Preguntas posibles del docente

**¿Por qué el pronóstico es de Piura si se puede seleccionar un puerto?**<br>
La estimación del modelo es regional. El puerto se utiliza para mostrar referencias históricas; no se entrenó un modelo de pronóstico independiente para cada puerto.

**¿4,7 TMB es la predicción?**<br>
No. Es un valor observado en el monitoreo de DPA Paita para octubre de 2024. La corrida de pronóstico para octubre de 2025 dio una estimación regional distinta.

**¿El 0,838 de macro-F1 es lo que está sirviendo la pestaña Visión?**<br>
No necesariamente. El panel Laboratorio CV puede mostrar la corrida anterior de 72 imágenes y macro-F1 0,824. La cifra 0,838 corresponde a una evaluación posterior con 69 imágenes de test. Hay que identificar el checkpoint y la partición antes de asociar una cifra con una predicción en vivo.

**¿`NO_IDENTIFICABLE` demuestra que la especie está fuera del catálogo?**<br>
No. Es una abstención por confianza; no se validó como detector general de especies fuera del catálogo.

**¿El chatbot responde siempre?**<br>
No. Si el corpus no aporta respaldo aprobado, debe abstenerse. Además, Gemini depende de una API externa y puede fallar por disponibilidad o conectividad.

**¿La cita garantiza la respuesta?**<br>
No. La aplicación verifica la coincidencia del texto citado con el fragmento, documento y página. El usuario debe revisar que la fuente respalde la afirmación.

**¿El formulario agrega el dato a la base?**<br>
No. Lo valida y permite descargarlo como CSV; no modifica el dataset usado por los paneles.

## 7. Guion oral breve de apertura y cierre

### Apertura

> “BioMar Intelligence es un prototipo académico de apoyo a la revisión de información pesquera. Integra registros de desembarque, una clasificación visual experimental y búsqueda de documentos. Voy a mostrar cómo se validan entradas, cómo se distinguen observaciones y proyecciones y dónde interviene una persona.”

### Cierre

> “La demostración prueba la integración de los componentes, no su autorización para uso operativo. El modelo tabular no demuestra una mejora concluyente, la evaluación visual depende del split y checkpoint, y el RAG todavía requiere validar sus etiquetas y el umbral. La decisión final y la comprobación de fuentes permanecen en manos de una persona competente.”

## 8. Lista de comprobación final

- [ ] Datos y agregados locales cargan; filtros muestran el corte esperado.
- [ ] **Ingreso tabular** valida un registro y muestra el error al omitir un campo requerido.
- [ ] Sé explicar que el CSV descargado no se guarda en el dataset.
- [ ] Pronóstico configurado para `POTA`, `2025-10`, `DPA PAITA`.
- [ ] Puedo diferenciar 7.815,94 TMB regionales de la referencia portuaria de 252,71 TMB.
- [ ] Fotografía de prueba abierta y etiqueta de referencia conocida.
- [ ] Confirmé qué checkpoint usa la vista y qué split muestra **Laboratorio CV**.
- [ ] Gemini probado previamente; no se proyecta `.env` ni se divulga la clave.
- [ ] Consultas positiva y sin respaldo listas para el chatbot.
- [ ] Si el RAG se abstiene, explicaré la configuración `demo` y no improvisaré una cita.
- [ ] En el agente, decidiré de manera honesta: aprobar, corregir, rechazar o dejar pendiente.
- [ ] Cierro mostrando **Límites y ética** y explicando que no se automatizan decisiones oficiales.

Para el alcance y las discrepancias documentales consulta [aclaraciones.md](./aclaraciones.md). Para operación paso a paso consulta el [manual de usuario](./manual_usuario.md) y el [manual técnico](./manual_tecnico.md).
