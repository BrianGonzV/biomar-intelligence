# BioMar Intelligence

Prototipo académico para explorar desembarques mensuales de Piura, probar un
pronóstico regional, revisar una clasificación visual experimental y recuperar
pasajes científicos con fuente y página. El agente integra cuatro herramientas
locales y exige revisión humana antes de exportar un informe.

## Inicio rápido en Windows

```powershell
uv sync --locked --extra rag --extra corpus --extra vision --group dev
uv run python -m zipfile -e ruta\al\biomar-piura-2026-07.zip .
uv run streamlit run app.py --server.address 127.0.0.1
```

El paquete local de datos se descarga desde la
[entrega de datos de GitHub](https://github.com/BrianGonzV/biomar-intelligence/releases/tag/datos-piura-2026-07).
No se usa DVC ni se descargan datos automáticamente. Si falta
`data/processed/desembarques.parquet`, ejecuta:

```powershell
uv run python -m src.data.ingest_tabular
uv run python -m src.data.monitoreo
```

## Validación y demo

```powershell
uv run pytest -q
uv run ruff check
uv run python -m src.rag.benchmark
uv run streamlit run app.py --server.address 127.0.0.1
```

`make eval-rag` y `make eval-rag-dense` ejecutan los benchmarks de recuperación.
La demo RAG es retrieval-only: muestra fragmentos, documento y página; no redacta
respuestas con un LLM. El umbral actual está marcado como `demo`, y sus etiquetas
no han tenido revisión independiente. El benchmark recupera 13/13 preguntas con
soporte y rechaza solo 2/7 preguntas sin soporte, por lo que cinco negativas aún
pueden pasar el corte.

El agente multimodal registra llamadas a visión, pronóstico, monitoreo y
recuperación documental. La persona puede aprobar, corregir o rechazar el
resultado; solo una aprobación habilita el DOCX.

Para preparar la galería de visión sin inventar licencias, consentimiento ni
fechas, ejecuta `uv run python -m src.vision.prepare --crear-plantilla` y revisa
los metadatos antes de entrenar. Los pesos de visión y las imágenes son archivos
locales; el paquete de datos de la entrega es necesario para reproducir la demo.

Consulta el [manual de usuario](docs/manual_usuario.md), el
[manual técnico](docs/manual_tecnico.md), las
[model cards](docs/model_card_ml.md) y la
[guía de sustentación](docs/guia_sustentacion.md) para el alcance, métricas y
limitaciones.
