# BioMar Intelligence — funcionalidades desarrolladas

Inventario funcional y técnico del contenido implementado en este repositorio. Describe la aplicación, los procesos de datos, el experimento de aprendizaje automático, sus herramientas de evaluación y los materiales de análisis y entrega. La unidad de desembarque se expresa como toneladas métricas (TMB). El alcance de los datos y del pronóstico es Piura, Perú.

## 1. Resumen del sistema

BioMar Intelligence es un piloto académico para explorar desembarques mensuales por punto de desembarque y especie. El sistema reúne:

- Una aplicación interactiva en Streamlit para consultar observaciones, visualizar patrones, inspeccionar mapas, revisar la evaluación de modelos y ejecutar un escenario explicable.
- Una canalización para leer y normalizar archivos tabulares, informar problemas de calidad, validar el esquema y generar datos Parquet.
- Análisis de continuidad y notebooks de viabilidad y análisis exploratorio (EDA).
- Un flujo experimental de pronóstico regional de un paso para pota, concha de abanico y merluza.
- Una capa geográfica para ubicar puntos con coordenadas verificadas y dibujar el límite departamental de Piura.
- Artefactos y documentación para reproducir, auditar y comunicar el piloto.

La aplicación se inicia con `uv run streamlit run app.py --server.address 127.0.0.1`. Antes requiere el agregado mensual; las vistas del pronóstico y del laboratorio también dependen de los artefactos de evaluación presentes en `eval/ml/`.

## 2. Aplicación interactiva

La interfaz actual integra nueve paneles: **Desembarques**, **Pronóstico**, **Laboratorio ML**, **Mapa** y **Escenario 2**, **Vision**, **Laboratorio CV**, **Asistente** y **Limites y etica**. Todos comparten los filtros laterales de puerto, especie y periodo. El filtro de fechas permite seleccionar meses observados y el siguiente mes al corte. Los filtros se mantienen al cambiar de panel. Los datos agregados y el informe de evaluación se almacenan en caché y su fecha de modificación se usa para invalidar la caché.

### 2.1 Desembarques

- Presenta el volumen del mes seleccionado y su variación interanual cuando hay datos comparables.
- Calcula el mes pico y el puerto con mayor volumen dentro de la selección.
- Grafica la serie mensual observada sin unir visualmente huecos de datos.
- Para el siguiente mes al corte, si se han seleccionado todos los puertos y una especie del piloto, añade la proyección experimental y su intervalo del 90 %.
- Ofrece mapa de calor por año y mes, rankings de los diez principales puertos y especies, pequeños múltiplos para las seis especies con mayor volumen, distribución estacional por mes y descomposición STL (tendencia, componente estacional y residuo).
- STL se muestra solo con al menos 24 meses consecutivos completos; si no, la interfaz explica el requisito. Si no hay observaciones aplicables, presenta un aviso en vez de gráficos vacíos.
- Las gráficas incluyen una anotación con la fuente y el corte de los datos.

### 2.2 Pronóstico

- Pronostica el volumen regional para el mes elegido y presenta el baseline estacional y el promedio histórico regional como referencias.
- Acepta un puerto para añadir su promedio histórico de ese mes del año; el valor pronosticado sigue siendo regional.
- Muestra advertencias de alcance, calidad o disponibilidad de datos.
- Incluye la serie histórica con la proyección y su intervalo; presenta la explicación local SHAP por variable.
- Permite variar la anomalía Niño 1+2 de dos meses antes dentro del rango observado en el entrenamiento y consultar la sensibilidad del modelo. Se etiqueta como escenario hipotético sin interpretación causal.
- Presenta campos del resultado en tabla y permite descargar el registro del pronóstico como CSV.
- La interfaz comunica estados no estimables (por ejemplo, historial insuficiente, mes fuera del rango permitido o artefacto ausente) mediante mensajes informativos.

### 2.3 Laboratorio ML

- Carga el informe persistido de evaluación; avisa cómo generarlo si falta.
- Presenta MAE y RMSE del test regional para baseline, Random Forest y Gradient Boosting, junto con el intervalo bootstrap de la diferencia de MAE.
- Muestra la cobertura empírica de los intervalos del modelo seleccionado.
- Permite filtrar las predicciones de test por periodo y especie y grafica valor real frente a predicho, residuos por fecha y mapa de calor de error absoluto por especie y mes.
- Evita presentar las métricas como métricas de puerto: si se selecciona un puerto, aclara que la evaluación es regional y solicita consultar todos los puertos.

### 2.4 Mapa

- Une los desembarques filtrados por puerto con el catálogo geográfico disponible.
- Dibuja puntos de tamaño proporcional al volumen y muestra nombre y procedencia de coordenadas al pasar el cursor.
- Si existe el GeoJSON, dibuja el límite departamental de Piura como fondo.
- Informa que hay puntos con observaciones sin coordenadas verificadas, presenta una tabla de volumen por puerto y deja visible el corte de datos.

### 2.5 Escenario 2

- Ofrece una interacción conversacional guiada para una combinación de especie, puerto y mes, usando los filtros compartidos y las especies del piloto.
- Al ejecutar, corre el grafo descrito en la sección 6: pronóstico, comparación de monitoreo, recuperación de referencias regulatorias locales y síntesis determinista.
- Presenta referencias históricas regionales y del puerto (si aplica), fragmentos recuperados con enlaces a la fuente y la traza de pasos ejecutados.
- Permite descargar el resultado completo y su traza como JSON.

## 3. Ingesta, normalización y calidad de datos

Implementación principal en `src/data/ingest_tabular.py`; el mapeo configurable de archivos y columnas está en `configs/ingesta.yaml`.

- Lee fuentes CSV y XLSX, con lectura de texto UTF-8 con BOM y alternativa Latin-1 para la función de reparación del CSV.
- Puede reparar filas CSV en que una cifra de una columna numérica tiene comas de miles sin comillas (por ejemplo `3,027.378`), recombinando los fragmentos de esa columna.
- Convierte tablas con un mes por columna a formato largo y reconoce nombres de meses completos y abreviados en español, incluidas variantes `SET`/`SEP`.
- Admite obtener año y mes desde una columna de fecha con formato indicado, renombrar campos, conservar campos extra y agregar constantes configuradas.
- Normaliza puerto y especie con espacios recortados y mayúsculas, convierte toneladas a número y conserva valores no interpretables como faltantes.
- Consolida filas con la misma clave puerto-especie-año-mes (por ejemplo, diferencias de mayúsculas en nombres), suma toneladas preservando el faltante cuando no existe ningún valor, y conserva fuente, fecha de descarga y campos extra.
- Omite fuentes ausentes con aviso. Si no encuentra ninguna fuente utilizable, termina con un mensaje de error.
- Separa las filas sin especie —puntos sin registro de especie/volumen— de la tabla principal; las exporta aparte para no interpretarlas como desembarques cero.
- Genera `data/processed/desembarques.parquet` y `data/processed/puntos_mes_sin_especie.csv`; informa conteos y resumen de calidad.

`src/data/schemas.py` define el contrato Pandera: puerto y especie no vacíos, año entre 1990 y 2100, mes entre 1 y 12, toneladas no negativas o nulas, fuente y fecha de descarga requeridas y unicidad por puerto, especie, año, mes y fuente. El reporte de calidad cuenta filas, nulos por columna, duplicados por clave analítica y toneladas negativas.

La configuración actual ingiere el corte de DIREPRO Piura de julio de 2026 y mapea también provincia, distrito, tipo de puerto y UBIGEO.

## 4. Viabilidad y exploración de datos

### Viabilidad

`src/data/viabilidad.py` calcula, por serie, fechas inicial y final, meses con dato, meses esperados, huecos, racha mensual continua y volumen total. El umbral predeterminado es de 36 meses consecutivos. No trata un hueco como cero. Puede evaluar series agrupadas por puerto y especie, solo por especie o solo por puerto, sumando primero las dimensiones omitidas. Su comando genera tres CSV bajo `docs/tabla_viabilidad_*.csv`.

El notebook `notebooks/00_viabilidad.ipynb` permite inspeccionar el formato y la calidad de la fuente, comparar los tres niveles de agrupación, filtrar las especies candidatas y exportar las tablas para sustentar la decisión de alcance.

### EDA

`notebooks/01_eda.ipynb` explora cobertura por punto, series de las especies de mayor volumen, distribución mensual, calor año-mes, descomposición STL, valores extremos con una regla descriptiva de tres desviaciones estándar y asociación exploratoria entre desembarques piloto y la anomalía Niño 1+2 con rezago de dos meses. Guarda las figuras para los informes. Sus conclusiones documentadas describen los patrones como exploratorios, no causales.

## 5. Agregados y monitoreo

`src/data/monitoreo.py` construye un agregado mensual con clave puerto-especie-fecha y lo escribe en `data/aggregates/desembarques_mensuales.parquet`. El filtro acepta inicio y fin en formato `AAAA-MM` y puerto/especie opcionales. El reporte mensual compara cada mes seleccionado con el mismo mes del año anterior y devuelve:

- Total de toneladas del periodo y total de referencia anual.
- Variación porcentual, solo cuando todos los meses tienen datos en ambos periodos y el total de referencia es distinto de cero.
- Observaciones mensuales con valor actual y valor del año anterior.
- Advertencias cuando hay meses ausentes o no se puede calcular una comparación completa.

El contrato Pydantic limita periodos a meses válidos y el intervalo máximo a 60 meses. Las sumas respetan los faltantes.

## 6. Escenario de flujo con LangGraph y recuperación documental

`src/core/escenario_ml.py` implementa un flujo secuencial con estado tipado y traza:

1. **Pronóstico:** valida especie/mes y llama al contrato regional. Si la solicitud tiene formato de mes inválido, produce `entrada_invalida`; si no logra una estimación, el flujo termina con ese estado.
2. **Monitoreo:** para pronósticos estimables, calcula el reporte del mismo mes del año anterior con los filtros de especie y puerto.
3. **Recuperación:** carga en caché `data/raw/vedas.csv`, construye texto con especie, tipo, inicio, ámbito y norma y aplica TF-IDF. Considera únicamente publicaciones anteriores al mes consultado, filtra por especie, exige relevancia mínima de 0,15 y devuelve hasta dos fragmentos con enlace.
4. **Síntesis:** forma un mensaje determinista con estimación e intervalo nominal del 90 %, advierte si el intervalo es amplio y comunica si el corpus no respalda la consulta.

La salida incluye estado, mensaje, pronóstico, monitoreo, fragmentos y secuencia de nodos recorridos. Es recuperación sobre un corpus local pequeño, no una respuesta generada por un modelo de lenguaje ni una búsqueda en tiempo real.

## 7. Datos geográficos

`src/geo/loaders.py` lee los puertos desde CSV, descarta registros sin latitud/longitud para producir puntos GeoPandas en EPSG:4326, comprueba coordenadas contra una caja aproximada del territorio peruano y convierte capas de límites con CRS declarado a EPSG:4326. Define EPSG:32717 como CRS métrico de referencia para la costa norte. El mapa exige procedencia explícita de coordenadas; el código de comprobación de ubicación es un control grosero, no una validación de precisión geodésica.

`data/geo/puertos.csv` documenta coordenadas y sus fuentes. Algunas ubicaciones carecen de coordenadas verificadas. `data/geo/piura.geojson` aporta el límite departamental referencial. `docs/capa_geoespacial_piura.md` explica procedencia y precisión; no se geocodifican automáticamente puntos privados anónimos.

## 8. Variables y pronóstico experimental

### Alcance y contrato

`src/ml/pronostico.py` define modelos Pydantic para solicitudes, referencias históricas y respuestas. Normaliza especie y puerto a mayúsculas, valida mes `AAAA-MM`, y devuelve estados de negocio `estimado`, `sin_historial`, `fuera_de_rango` y `modelo_no_cargado`. Un formato de entrada inválido se expresa como error de validación. Las lecturas de modelo/datos se cachean por ruta y fecha de modificación.

El piloto cubre solo POTA, CONCHA DE ABANICO y MERLUZA. La predicción corresponde a Piura regional. Una consulta por puerto añade la media histórica del mismo mes del año para ese puerto, pero no transforma el modelo en un estimador local. Se limita al primer mes del test reservado en adelante hasta un mes después del corte de datos, requiere el mes regional inmediatamente anterior observado y advierte sobre valores de rezago superiores a los del entrenamiento, regulación desconocida, artefacto ausente y carácter retrospectivo/experimental.

El resultado estimable contiene estimación puntual no negativa, nombre de modelo, baseline, bandas del 80 % y 90 %, promedio histórico regional, referencia por puerto opcional y advertencias. Los límites se anidan, incluyen el punto y se recortan para no ser negativos.

### Variables

`src/ml/features.py` agrega por especie y mes a nivel regional y construye rezagos 1, 2, 3, 6 y 12 meses, medias móviles de 3 y 6 meses que excluyen el mes objetivo, codificación seno/coseno del mes y especie. Reindexa la frecuencia mensual para que meses ausentes permanezcan nulos. La función de variables externas incorpora anomalía NOAA Niño 1+2 con rezago de dos meses y una bandera de veda solo si la medida está documentada y publicada antes del objetivo; casos no confirmados quedan desconocidos. Las pruebas de funciones verifican que no se filtren valores futuros ni el objetivo a sus propios predictores.

### Entrenamiento y validación

`src/ml/baseline.py` calcula promedios estacionales por especie con respaldo al promedio general de la especie y rechaza objetivo nulo, duplicidad especie-fecha o falta de historial.

`src/ml/pipelines.py` define Random Forest (RF) y Gradient Boosting Regressor (GBR), con codificación one-hot de especie, imputación mediana y escalado de variables numéricas e imputación constante `-1` para el estado desconocido de veda. La validación temporal usa ventanas expansivas por meses calendario y un mes de separación; los folds incluyen meses calendario completos aunque falten observaciones.

`src/ml/entrenar.py` ejecuta optimización de hiperparámetros con Optuna y semilla 42, compara RF y GBR contra baseline, elige por menor MAE de validación, ajusta modelos de cuantiles para bandas nominales 80 % y 90 %, y evalúa particiones de entrenamiento, validación y test reservadas. El split actual está en `data/splits/ml_split.json`: entrenamiento 2022-01 a 2025-01, validación 2025-02 a 2025-07, test 2025-08 a 2026-07; CV expansiva con tres splits, cuatro meses de validación y gap de un mes.

El entrenamiento produce manifiesto de selección con parámetros, CV, versiones y hashes SHA-256; CSV de ensayos Optuna; importancias de hiperparámetros; métricas MAE/RMSE; predicciones/residuos por modelo y partición; intervalos y cobertura; gráficos de evaluación; explicación SHAP e importancia por permutación; comparación bootstrap por bloques de meses para la diferencia de MAE; y paquete `modelo.joblib` con modelo, cuantiles, baseline, fondo SHAP y metadatos. El test reservado no se reevalúa encima de un resultado existente: para una corrida nueva debe usarse otra carpeta vacía.

El código ofrece el registro local de experimentos y artefactos en MLflow (SQLite), y el registro de modelo `biomar-piura`. La opción `--solo-registro` reconstruye el tracking a partir de los resultados guardados; `--salida` permite elegir carpeta y `--trials` variar el número de intentos de Optuna.

### Interpretación y límites medidos

La model card registra que se eligió RF por el menor MAE de validación entre RF y GBR, aunque el baseline obtuvo el menor MAE de validación entre los tres. En el test, el MAE fue 3.882,09 TMB para baseline, 3.698,34 para RF y 3.698,60 para GBR; el RMSE de RF fue 6.842,98 TMB. La diferencia de MAE RF-baseline fue −183,76 TMB con IC bootstrap del 95 % de −565,73 a +250,44, compatible con ausencia de mejora concluyente. La cobertura observada fue 25/36 para banda 80 % y 28/36 para banda 90 %.

Por ello, el pronóstico es demostrativo y retrospectivo, de un paso y escala regional. No estima biomasa ni capturas, no es una predicción de puerto, no tiene interpretación causal y no se documenta como base para cuotas, fiscalización o decisiones operativas. Los datos de entrenamiento disponibles no capturan el efecto de las vedas incorporadas después; el calendario regulatorio es parcial. Los errores mayores y bandas cortas en episodios de alto volumen están documentados en los resultados y material de auditoría.

## 9. Recolección de evidencia de evaluación

`src/ml/evidencia.py` genera evidencia sin volver a entrenar ni reevaluar el modelo: ejecuta seis consultas de agente (normales, difíciles y errores esperados), contrasta estados, ubicación regional, intervalo, traza y referencias; mide 30 veces, tras calentamiento, lectura del agregado, filtro/reporte, acceso cacheado al modelo y ejecución del grafo; exporta gráficos estáticos; y genera CSV de errores absolutos y observaciones fuera de bandas 80 %/90 %. Si algún caso de agente falla, termina con error.

Sus salidas se guardan en `eval/` (casos de agente, JSON del escenario, tiempos y errores) y en `docs/figuras/` (copias de evaluación, SHAP y permutación y mapa estático). Los tiempos son mediciones locales dependientes de máquina; no constituyen una garantía de rendimiento.

## 10. Documentación, resultados y artefactos incluidos

- `README.md`: alcance del piloto y primeros comandos.
- `docs/manual_tecnico.md`: recuperación DVC/datos, reproducción de agregados y ML, contratos de integración y mediciones locales.
- `docs/datasheet_tabular.md`, `docs/inventario_datos_tabulares.md`: definición, procedencia, licencia, campos, tratamiento y limitaciones de los insumos.
- `docs/informe_viabilidad.md`, `docs/tabla_viabilidad_*.csv`: análisis de continuidad y series que cumplen el umbral.
- `docs/eda_conclusiones.md`, `docs/figuras/eda_*.png`: conclusiones y figuras exploratorias.
- `docs/model_card_ml.md`, `docs/metricas_aceptacion.md`, `docs/auditoria_cifras_ml.md`: protocolo, métricas, aceptación y revisión de resultados.
- `docs/calendario_veda.md`: medidas regulatorias del piloto, alcance, fuentes y advertencias.
- `docs/capa_geoespacial_piura.md`: procedencia de puntos y límite regional.
- `docs/ux/catalogo_visualizaciones.md`: inventario de preguntas y visualizaciones.
- `docs/informe_parcial_cap4_datos_ml.md`, `docs/informe_datos_ml_cap5_7.md`, `docs/ensayo_sustentacion_ml.md`, `docs/poster_abstract_ml.md`: materiales de informe y sustentación.
- `docs/antecedentes_ml.bib`, `docs/antecedentes_ml_candidatos.md`, `docs/matriz_filas_integrante1.md`: referencias académicas y matriz de antecedentes.
- `docs/bitacora_integrante1_etapa1.md`, `docs/entrega_integrante1.md`, `docs/prueba_usuarios.md`, `docs/pruebas/escenario_2.md` y su captura: bitácora, coordinación, sesión de usuarios y evidencia del escenario.
- `eval/ml/`: selección, resultados, modelo serializado, registro MLflow, tablas de Optuna e imágenes de evaluación, SHAP y permutación.
- `data/raw/`: CSV de NOAA Niño 1+2 y calendario local de vedas; `data/geo/`: puntos y límite; `data/splits/`: protocolo temporal.
- `dvc.yaml` y `dvc.lock`: etapas declaradas para crear agregados y ejecutar la evaluación ML congelada, junto con huellas de dependencias y salidas.
- `pyproject.toml` y `uv.lock`: dependencias y entorno bloqueado; `tests/`: pruebas automatizadas de ingesta, esquema, viabilidad, features, baseline, monitoreo, gráficos, geografía, robustez ML y persistencia de filtros.

Los datos voluminosos de desembarque procesado y agregados, así como el CSV original, están gestionados por DVC y tienen archivos puntero `.dvc`; un clon puede requerir recuperar el paquete de datos indicado en el manual antes de ejecutar la aplicación o reconstruir resultados.

## 11. Visión computacional y mapas (Integrante 2)

En esta rama también están presentes los cambios de Integrante 2 que ya existían antes de iniciar Integrante 3. El detalle y los límites se mantienen en `docs/informe_final_integrante2.md` y `docs/auditoria_integrante2.md`. Se incorporaron navegación de visión/laboratorio CV, configuración de clases y anotación, protocolos de captura/consentimiento/datasheet, auditoría de etiquetas y robustez, componentes de mapa y pruebas. El informe del integrante especifica que no hay fotos autorizadas, un modelo entrenado ni métricas visuales reales; por ello el inventario no trata esos artefactos como resultados de desempeño.

## 12. Recuperación documental, LLM y base científica (Integrante 3)

La rama `feature/rag-integrante-3` conserva los cambios sin commit de Integrante 2 y agrega un módulo RAG independiente. `docs/auditoria_integrante3.md` conserva el diagnóstico inicial y una actualización de estado por entregable.

### Corpus y procesamiento

- `src/rag/ingestion.py` valida el manifest, dominio institucional HTTPS, aprobación/licencia, firma PDF, tamaño, hash/duplicados y no sobrescritura; registra errores.
- Se descargaron dos documentos IMARPE cuyos derechos CC BY 4.0 se verificaron individualmente en metadatos del repositorio: guía de peces de arrastre (2018) y artículo sobre pota (2018). Atribución, páginas, checksum y URLs están en `docs/inventario_corpus.md` y `data/corpus/manifest.csv`.
- `src/rag/extraction.py` genera JSONL por página y marca páginas sin texto para OCR. De 154 páginas, 153 tienen texto extraíble; una página del artículo de pota requiere OCR. No se inventa texto ausente.
- `src/rag/chunking.py` crea variantes reproducibles 300/500/800 tokens, solapamiento 40 y metadatos con documento, página, especie, tipo, fuente y vigencia. El corpus textual y los chunks están en `data/corpus_text/` y `data/corpus_chunks/`.

### Recuperación, evaluación y generación

- `src/rag/retriever.py`: BM25, filtros, adaptador para ranking denso y fusión RRF; contempla `sin_respaldo`. El umbral es inicial y requiere calibración.
- `src/rag/embeddings.py` y `src/rag/index.py`: adaptadores opcionales Sentence Transformers BGE-M3 / multilingual-e5 y Chroma; modelos no descargados ni comparados en esta entrega.
- `src/rag/chain.py`, `schemas.py`, `llm/client.py`: cadena LCEL, salida Pydantic, verificación de existencia/localización/cita literal y proveedores OpenAI/Ollama configurables por ambiente. No hay secretos incorporados. Verificar la cita literalmente no demuestra por sí solo que toda afirmación se desprenda semánticamente del texto.
- `src/rag/memory.py`, `safety.py` y `tools.py`: memoria efímera aislada por sesión, controles básicos de inyección/dominio/vigencia y herramienta `buscar_ficha_especie` para integración futura.
- `app.py` agrega paneles **Asistente** y **Límites y ética**. Sin proveedor LLM, la pantalla recupera fragmentos y no simula una respuesta generada.
- `eval/rag_preguntas_semilla.csv` y `eval/rag_eval.csv` organizan casos respaldados y negativos; `src/rag/evaluation.py` ofrece Hit@k, Recall@k, MRR y nDCG. No se reportan métricas del corpus ni comparación de modelos porque falta anotación experta/calibración y descarga de pesos.

### Material científico y operativo

`docs/estrategia_busqueda.md`, `docs/matriz_antecedentes.md`, `docs/antecedentes_rag.bib`, `docs/entrevistas/`, `docs/mapa_proceso.png`, `docs/capitulo_I_introduccion.md`, `docs/datasheet_corpus.md`, `docs/metodologia_rag.md`, `docs/capitulos_V_VI_rag.md`, `docs/analisis_riesgos_rag.md`, `docs/fallas_rag.md` y `docs/escenario_3_rag.md` documentan el trabajo y distinguen propuesta de procedimiento validado. No se inventaron entrevistas, objetivos oficiales ni resultados comparativos. El informe final integrado, presentación, aprobación ética, entrevistas, revisión experta y evidencia de autoría conjunta requieren insumos del equipo y permanecen pendientes.

## 11. Comandos operativos documentados

Desde la raíz del repositorio y con Python 3.12:

```powershell
uv sync --locked
uv run dvc checkout
uv run dvc status
uv run python -m src.data.ingest_tabular
uv run python -m src.data.viabilidad
uv run dvc repro agregados
uv run python -m src.ml.entrenar --salida eval/reproduccion --trials 16
uv run python -m src.ml.entrenar --solo-registro
uv run python -m src.ml.evidencia
uv run streamlit run app.py --server.address 127.0.0.1
```

La etapa DVC `agregados` construye el Parquet mensual. La etapa `evaluacion_ml` se declara congelada para proteger el test reservado; su ejecución documentada requiere seleccionar una carpeta de salida vacía para el experimento reproducido.

## 12. Estructura funcional del código

| Ruta | Responsabilidad |
|---|---|
| `app.py` | Configuración de Streamlit, filtros compartidos y navegación entre paneles. |
| `src/data/ingest_tabular.py` | Lectura, reparación, normalización, consolidación y exportación. |
| `src/data/schemas.py` | Esquema de datos y reporte de calidad. |
| `src/data/viabilidad.py` | Cobertura, huecos y rachas de continuidad. |
| `src/data/monitoreo.py` | Agregados mensuales, filtros y comparación interanual. |
| `src/geo/loaders.py` | Lectura, CRS y controles de puntos/límites geográficos. |
| `src/ml/features.py` | Variables temporales y contexto NOAA/vedas. |
| `src/ml/baseline.py` | Referencia estacional simple. |
| `src/ml/pipelines.py` | Preprocesamiento, candidatos y validación temporal. |
| `src/ml/entrenar.py` | Optimización, selección, evaluación, artefactos y registro MLflow. |
| `src/ml/pronostico.py` | Contrato de inferencia regional y explicación SHAP local. |
| `src/ml/evidencia.py` | Casos de escenario, tiempos locales y exportación de evidencia. |
| `src/core/escenario_ml.py` | Grafo LangGraph de pronóstico, monitoreo, recuperación y síntesis. |
| `src/ui/charts.py` | Series, mapa de calor, rankings, múltiplos, STL y estacionalidad. |
| `src/ui/dashboard_ml.py` | Filtros, vistas, interacción, tabla y descargas. |
| `notebooks/` | Cuadernos reproducibles de viabilidad y EDA. |

## 13. Visión artificial y cartografía ampliada (Integrante 2)

Esta sección documenta la ampliación experimental incorporada en la rama de
trabajo. Los componentes de visión están implementados como código y contratos,
pero todavía no existe un dataset de fotografías ni un checkpoint entrenado.
Por ello, la interfaz comunica la ausencia del modelo y no muestra métricas
inventadas.

- **Gobierno de imágenes:** catálogo propuesto, criterios de procedencia/licencia,
  plantilla de consentimiento, protocolo de captura, clases taxonómicas
  explícitamente no aprobadas, datasheet, model card, guía de anotación y
  configuración Label Studio.
- **Dataset y calidad:** contrato Pydantic para metadatos, validación de formato,
  tamaño y decodificación, hashes SHA-256 y perceptuales, detección no
  destructiva de duplicados para revisión manual, acuerdo Cohen's Kappa y
  partición agrupada por ejemplar/sesión con control de fuga.
- **Modelado CV:** transformaciones de aumento, baseline mayoritario,
  embeddings ResNet18 con regresión logística, CLIP zero-shot opcional,
  entrenamiento transfer learning ResNet18/EfficientNet-B0, búsqueda Optuna
  limitada a validación, evaluación independiente, calibración temperature
  scaling, ECE, curva cobertura-riesgo y selector de rechazo sujeto a un riesgo
  máximo elegido por el operador.
- **Inferencia y revisión:** `identificar_especie` valida bytes, formato, MIME,
  tamaño y píxeles; devuelve estados Pydantic para imagen no evaluable, modelo
  ausente, error técnico, predicción y rechazo configurado. El panel Streamlit
  ofrece carga, top-k, confianza calibrada cuando hay checkpoint, Grad-CAM,
  advertencias y descarga JSON. El laboratorio presenta el artefacto de test
  persistido cuando exista.
- **Exportación y mapas:** módulo de exportación ONNX y medición por proveedor
  disponible (CPU y CUDA cuando ONNX Runtime lo exponga); descarga del mapa
  actual como HTML autónomo y PNG local; animación mensual, columnas 3D sin
  tiles remotos, coropleta del único polígono departamental y comparación de dos
  puertos. La capa regional no permite coropletas por puerto y los sparklines
  por punto no están implementados.
- **Verificación documental:** `docs/informe_final_integrante2.md` resume
  archivos, estados, límites y comandos. `docs/auditoria_integrante2.md`
  conserva la trazabilidad de tareas; las actividades que requieren fotos,
  especialista, usuarios, feria o grabación siguen pendientes/bloqueadas.

El inventario actual de `data/raw/images/metadata.csv` tiene cero registros y
`eval/vision/resumen_dataset.json` informa cero archivos válidos y autorizados.
No se ha ejecutado entrenamiento, calibración empírica, evaluación de test,
Grad-CAM real, benchmark ONNX ni prueba offline de red. Las dependencias de
visión están declaradas como extra opcional `vision`; se encuentran en
`pyproject.toml`/`uv.lock`, pero el entorno de verificación no las instala.

