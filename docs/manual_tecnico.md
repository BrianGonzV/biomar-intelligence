# Manual técnico de datos y ML (E4-P1-05)

## Datos locales

Se usa Python 3.12 y `uv.lock`. Ejecuta los comandos desde la raíz. No se usa
DVC ni hay un remote para recuperar archivos automáticamente. En un clon limpio,
descarga el paquete de datos de la
[entrega de GitHub](https://github.com/BrianGonzV/biomar-intelligence/releases/tag/datos-piura-2026-07)
y extráelo desde la raíz:

```powershell
uv sync --locked --extra rag --extra corpus --extra vision --group dev
uv run python -m zipfile -e ruta/al/biomar-piura-2026-07.zip .
```

Para reconstruir los derivados, verifica que esté disponible el CSV en
`data/raw/piura_desembarque_2026-07.csv`. También puedes obtener el [CSV oficial
de julio de 2026](https://www.datosabiertos.gob.pe/dataset/volumen-de-desembarque-mensual-de-recursos-hidrobiol%C3%B3gicos-por-puerto-y-por-especie-en-la-2)
y guardarlo en esa ruta. La ingesta valida y crea el Parquet procesado; el
módulo de monitoreo crea el agregado que usa la interfaz:

```powershell
uv run python -m src.data.ingest_tabular
uv run python -m src.data.monitoreo
uv run pytest --cov=src.data --cov=src.ml --cov-report=term-missing
```

La [ficha tabular](datasheet_tabular.md) explica campos, unidades y faltantes. El filtro de
puerto actúa sobre referencias históricas y observaciones. El pronóstico conserva la escala
regional con pota, concha de abanico y merluza. Los puntos privados anónimos figuran en la tabla.

## Experimento ML

`data/splits/ml_split.json` preserva entrenamiento, validación, test y las ventanas
de Optuna. La evaluación de un paso usa valores previos al mes objetivo, incluidos
los meses ya observados durante el test. El gap evita que ese mes entre en el ajuste
del fold. El protocolo supone la disponibilidad de las observaciones anteriores a
cada objetivo y utiliza el mismo supuesto en los tres modelos.

Para una reproducción independiente del experimento usa una carpeta vacía. El
script conserva la salida anterior y comprueba que la carpeta elegida carece de
un resultado reservado previo. No ejecutes entrenamiento sobre el test final
antes de cerrar la comparación.

```powershell
uv run python -m src.ml.entrenar --salida eval/reproduccion --trials 16
uv run python -m src.ml.entrenar --solo-registro
uv run python -m src.ml.evidencia
```

`--solo-registro` reconstruye el tracking y el registro SQLite local de MLflow con
las métricas persistidas. El producto registrado centraliza el estimador y su
preprocesamiento. El joblib empaqueta además el baseline y los intervalos. Usa
artefactos generados por el repositorio.

## Contratos de integración

- `src.ml.pronostico.pronosticar_desembarque(especie, mes, puerto=None)` devuelve
  `Pronostico` Pydantic. El mes usa formato AAAA-MM. Devuelve un estado de negocio para
  falta de historial, fuera de rango y artefacto ausente. Los errores de formato se
  notifican como `ValidationError`.
- `src.data.monitoreo.generar_reporte_monitoreo(periodo)` recibe un mes o filtros de
  inicio y fin, con puerto y especie opcionales. Devuelve `ReporteMonitoreo`.
- `src.core.escenario_ml.escenario_ml.invoke(entrada)` recibe especie, mes y puerto.
  Devuelve proyección, monitoreo de referencia, fragmentos oficiales y traza. La
  versión de este piloto usa un corpus local regulatorio de tres fichas y una
  síntesis determinista.

## Rendimiento local (E3-P1-08 y E4-P1-03)

Se hicieron 30 repeticiones por operación después de un calentamiento en Windows.
El cronómetro del escenario cubre el grafo, el acceso al modelo y la recuperación
local. En Edge local se midieron diez repeticiones desde el clic en «Ejecutar escenario»
hasta que apareció el resultado. Los valores pueden cambiar según la máquina.

| Operación | Mediana (ms) | P95 (ms) |
|---|---:|---:|
| Lectura del Parquet agregado | 2,56 | 3,55 |
| Filtro y resumen del tablero | 4,36 | 4,89 |
| Acceso al modelo en caché | 0,03 | 0,06 |
| Grafo del Escenario 2 | 66,55 | 107,74 |
| Escenario 2 en Edge local | 414,71 | 452,04 |

La app cachea agregados y resultados con invalidación por modificación del archivo.
El servicio de pronóstico reutiliza el modelo y la tabla procesada en el proceso.
[Mediciones del grafo y datos](../eval/tiempos_ml.json) ·
[Mediciones del navegador](../eval/tiempos_navegador_escenario_2.json)

La batería local pasó 40 pruebas. La cobertura fue de 100 % en esquemas, 96 % en
variables, 93 % en monitoreo y 83 % en pronóstico. El aviso de scikit-learn sobre
la columna de veda corresponde a una variable sin observaciones durante el ajuste.
[Informe de cobertura](../eval/cobertura_ml.json)

## Visión artificial y mapas ampliados (Integrante 2)

La visión se mantiene aislada en `src/vision/` y sus dependencias son opcionales.
Sin ellas, la aplicación base y los módulos tabulares no requieren PyTorch ni
ONNX Runtime. Sincroniza la extensión solo cuando se prepare el entorno de CV:

```powershell
uv sync --locked --extra vision
uv run python -m src.vision.prepare
uv run streamlit run app.py --server.address 127.0.0.1
```

El primer comando de preparación audita `data/raw/images/metadata.csv` y los
archivos referenciados; genera integridad, SHA-256, pHash, candidatos de
duplicado y resumen en `eval/vision/`. No elimina archivos ni descarga pesos.
Con un inventario autorizado suficiente, crea `data/splits/vision_split.csv`
agrupado por ejemplar y sesión. No agregues fotos al split hasta completar
licencia/consentimiento, clase revisada y calidad evaluable.

El entrenamiento requiere split con train/validation/test y metadatos
autorizados. Se ejecuta desde Python con `src.vision.training.entrenar`; usa
ResNet18 o EfficientNet-B0 y calibra temperatura solo sobre validation. El
ajuste de hiperparámetros está disponible en:

```powershell
uv run python -m src.vision.tuning --architecture resnet18 --trials 12
```

La evaluación independiente se ejecuta con `python -m src.vision.evaluation`
después de generar un checkpoint. Baselines están en `src.vision.baselines`;
Grad-CAM en `src.vision.gradcam`; exportación/medición ONNX en
`src.vision.export`. Los pesos de TorchVision u OpenCLIP pueden requerir una
descarga explícita y aceptación de sus licencias; no se descargan al abrir la
aplicación. Para el prototipo se calibró Temperature Scaling y se seleccionó un
umbral provisional con validation; los criterios y límites están en
`docs/model_card_vision.md`.

Label Studio se configura con `configs/label_studio_vision.xml`; el manejo local
de archivos está descrito en `docs/guia_anotacion_vision.md`. Las imágenes no se
incluyen en Git por defecto. Registra procedencia, licencia y consentimiento en
los metadatos antes de usar cualquier archivo.

El panel **Visión** valida entrada, tamaño y decodificación, devuelve estados
explícitos si el modelo falta, presenta top-k y confianza calibrada cuando hay
checkpoint y permite inspeccionar Grad-CAM. **Laboratorio CV** presenta los
resultados persistidos disponibles. El dataset local tiene 376 archivos
legibles, 358 elegibles bajo la política experimental y resultados de un split
agrupado; las etiquetas siguen pendientes de revisión especialista y el modelo
no está aprobado para uso operativo. Ver `docs/pruebas/escenario_1.md`.

El mapa existente incorpora descarga HTML/PNG local, animación temporal,
comparación de dos puertos, vista 3D y límite departamental referencial. La única
geometría regional es Piura; no soporta coropletas por puerto. Las vistas usan
datos locales, pero no se ha ejecutado una prueba de aislamiento de red.

## Módulo documental RAG

Instala el corpus y el recuperador local con `uv sync --extra corpus --extra rag`.
Para reconstruir texto y fragmentos, usa `uv run python -m src.rag.extraction` y
`uv run python -m src.rag.chunking`; el índice vectorial opcional se prepara con
`uv run python -m src.rag.index`. La burbuja flotante Chatbot BioMar combina
fragmentos locales con Gemini mediante LangChain y valida la salida Pydantic.
Se verifica cada cita contra chunk, documento, página y texto recuperados; esa
comprobación no prueba entailment semántico completo. La consulta, filtros,
resultados resumidos y pasajes aprobados se envían a Google; no se envían
imágenes. Configura
`GOOGLE_API_KEY` o `GEMINI_API_KEY` en el `.env` local, nunca en el código.

El corpus está en `data/corpus`, el manifest en `data/corpus/manifest.csv`, el
texto por página en `data/corpus_text/` y los fragmentos en `data/corpus_chunks/`.
El umbral de BM25 de `configs/rag_threshold.json` está en modo `demo`; las
etiquetas no se han verificado independientemente. El benchmark de ranking no
demuestra exactitud semántica. El agente sintetiza resultados antes de la pausa
de revisión humana; sin clave o ante un fallo de Gemini, registra el error y
mantiene disponible la revisión de los resultados computados. No se indexa
normativa actual; las preguntas de vigencia o decisión administrativa deben
abstenerse. Ejecuta `uv run python -m src.rag.answer_benchmark` para comparar
sin/con RAG en 20 consultas; puede enviar hasta 40 solicitudes a Google. El
reporte deja fidelidad y cobertura de respuesta para valoración humana y verifica
localmente la coincidencia de citas. Ejecuta las pruebas con
`uv run pytest -q --basetemp=tests/.pytest-tmp` si el directorio temporal de
Windows no permite lectura.

Ver `docs/metodologia_rag.md`, `docs/datasheet_corpus.md`, `docs/analisis_riesgos_rag.md` y `docs/auditoria_integrante3.md` para alcance y limitaciones.
