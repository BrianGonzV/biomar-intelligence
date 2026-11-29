# BioMar Intelligence

Piloto académico de desembarques mensuales en Piura. La aplicación incluye observaciones,
pronóstico regional experimental, laboratorio ML, mapa y un escenario con referencias.

```powershell
uv sync --locked
uv run python -m zipfile -e ruta/al/biomar-piura-2026-07.zip .
uv run dvc status
uv run pytest -q
uv run streamlit run app.py --server.address 127.0.0.1
```

En un clon nuevo, descarga primero el ZIP desde la [entrega de datos del repositorio](https://github.com/BrianGonzV/biomar-intelligence/releases/tag/datos-piura-2026-07).

Consulta el [manual técnico](docs/manual_tecnico.md) para recuperar los datos en un
clon nuevo, reproducir el experimento y revisar los contratos. Los [resultados](docs/model_card_ml.md)
incluyen casos donde el pronóstico subestima los desembarques y las bandas quedan cortas.
La [guía de integración](docs/entrega_integrante1.md) indica los archivos que usa cada integrante.
