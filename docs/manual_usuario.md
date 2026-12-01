# Manual de usuario — BioMar Intelligence

**Estado:** guía del prototipo local. Las predicciones y reportes son
experimentales; este manual no acredita aprobación del Gate 3 ni de la Etapa 4.

## Iniciar

Desde la raíz del repositorio:

```powershell
uv sync --locked --extra rag --extra corpus --extra vision
uv run streamlit run app.py --server.address 127.0.0.1
```

La aplicación usa artefactos locales. Descarga el paquete de datos desde la
[entrega de GitHub](https://github.com/BrianGonzV/biomar-intelligence/releases/tag/datos-piura-2026-07)
y extráelo desde la raíz del proyecto. No se usa DVC ni hay descarga automática.
Si falta el agregado, confirma que existe
`data/processed/desembarques.parquet` y ejecuta
`uv run python -m src.data.monitoreo`.

## Vistas principales

- **Ingreso tabular (RF1):** valida un registro mensual con el esquema Pandera.
  Los campos de año, mes y toneladas respetan sus rangos; el volumen puede
  marcarse como faltante y la unidad indicada es TMB. El registro validado se
  puede descargar como CSV, pero no se guarda automáticamente en el dataset.
- **Desembarques:** observaciones mensuales y resúmenes para los filtros.
- **Pronóstico:** estimación regional experimental, baseline e intervalos.
- **Laboratorio ML:** métricas del test y limitaciones del modelo.
- **Mapa:** marcadores, animación mensual, columnas 3D y resumen regional. Los
  filtros de puerto, especie y periodo se comparten con otras vistas. Los
  puertos sin coordenadas permanecen en la tabla; no se les asigna ubicación.
- **Visión:** acepta JPG/JPEG, PNG y WebP hasta 20 MB. Propone una de cuatro
  especies o se abstiene. `NO_IDENTIFICABLE` es abstención, no una clase
  entrenada ni detección OOD validada. Consulta la confianza, las alternativas y
  Grad-CAM como apoyo, nunca como confirmación taxonómica. Las fechas disponibles
  proceden de `eventDate` de GBIF y son fechas de observación, no necesariamente
  la fecha exacta de la fotografía. En el conjunto de demo, 357 de 376 imágenes
  tienen fecha; las 19 restantes no se completan artificialmente. Solo imágenes
  con fecha, licencia admisible, calidad y curación confirmadas entran al split.
- **Agente multimodal:** permite foto opcional, especie manual, puerto y mes.
  Ejecuta herramientas locales y detiene el flujo para revisión humana. La
  persona puede aprobar, corregir especie o rechazar; una corrección vuelve a
  ejecutar cálculos. No confundas una prueba automática de esa pausa con una
  aprobación real de usuario.
- **Búsqueda documental (RAG):** recupera pasajes del corpus local por BM25 y
  presenta documento, página y texto; no redacta respuestas. El corte está
  marcado como demostración y sus etiquetas no tienen verificación humana
  independiente. No uses los fragmentos como norma vigente ni presentes el
  umbral como validación de producción.
- **Límites y ética:** alcance y advertencias del prototipo.

## Interpretar resultados

El checkpoint que carga la interfaz conserva su evaluación histórica de
macro-F1 0,824 sobre 72 imágenes. La experimentación más reciente usa otro split
(207/69/69): embeddings ResNet18 congelados obtuvieron macro-F1 0,839 en
validación y 0,838 en test; el candidato fine-tuned balanceado obtuvo 0,665 en
validación y 0,757 en test usando el mismo preprocesamiento de inferencia, por lo
que no fue seleccionado sobre el baseline. No compares resultados de splits
distintos. Las etiquetas esperan revisión taxonómica especializada. El
pronóstico tabular es regional para Piura, no un pronóstico del puerto. Lee los
intervalos y advertencias junto con la predicción; no uses el prototipo para
cuotas, fiscalización, sanciones ni decisiones comerciales.

Las fuentes RAG pueden ser incompletas o no corresponder al taxón consultado.
En el benchmark de recuperación, el corte acepta 13/13 preguntas con soporte y
rechaza solo 2/7 casos sin soporte (los otros 5 superan el corte). Las etiquetas
no están verificadas independientemente. Es una evaluación del ranking, no de
respuestas completas. La búsqueda bloquea consultas fuera del dominio,
instrucciones de inyección y solicitudes que requieren autoridad competente.
Abre el documento y comprueba la página antes de repetir una afirmación.

## Incidencias frecuentes

| Síntoma | Qué hacer |
|---|---|
| Una vista de datos aparece vacía | Comprueba que el agregado local existe y que cargó correctamente. |
| Visión muestra `modelo_no_cargado` | No hay predicción; no presentes una especie. El checkpoint no se descarga automáticamente. |
| Visión devuelve abstención | Solicita revisión experta; no fuerces una etiqueta. |
| RAG muestra solo pasajes | Es el comportamiento esperado: la demo no redacta respuestas. |
| El agente solicita revisión | Lee incertidumbres, pronóstico y recuperación; si monitoreo indica que no hay toneladas observadas, no lo interpretes como cero. Registra la decisión real de la persona. |
| Un puerto no aparece geolocalizado | Consulta la tabla; no inventes coordenadas. |

Conserva trazas y capturas sin publicar fotos privadas ni credenciales. Para
metodología, configuración y limitaciones consulta [manual_tecnico.md](manual_tecnico.md)
y [estado del Gate 3](pruebas/gate_3_estado.md).
