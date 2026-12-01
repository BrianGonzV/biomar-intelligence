# BioMar Intelligence

Piloto académico de desembarques mensuales en Piura. La aplicación incluye observaciones,
pronóstico regional experimental, laboratorio ML, mapa y un escenario con referencias.

```powershell
make setup
uv run python -m zipfile -e ruta/al/biomar-piura-2026-07.zip .
uv run dvc status
make test
make eval-all
uv run streamlit run app.py --server.address 127.0.0.1
```

En un clon nuevo, descarga primero el ZIP desde la [entrega de datos del repositorio](https://github.com/BrianGonzV/biomar-intelligence/releases/tag/datos-piura-2026-07).

`make eval-all` evalúa los artefactos ML y de visión existentes, genera las figuras y
ejecuta el benchmark RAG BM25 local; no reentrena ni descarga modelos de embeddings
o LLM. `make eval-rag` conserva el benchmark denso completo y puede descargar modelos.
Los datos y checkpoints locales siguen siendo necesarios para reproducir todas las
evaluaciones.

Consulta el [manual técnico](docs/manual_tecnico.md) para recuperar los datos en un
clon nuevo, reproducir el experimento y revisar los contratos. Los [resultados](docs/model_card_ml.md)
incluyen casos donde el pronóstico subestima los desembarques y las bandas quedan cortas.
La [guía de integración](docs/entrega_integrante1.md) indica los archivos que usa cada integrante.
