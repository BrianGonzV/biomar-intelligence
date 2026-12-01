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

Para preparar la instalación completa de desarrollo y ejecutar validaciones:

```powershell
make setup
make test
make lint
make vision-template
make eval-rag
make eval-rag-dense
make eval-all
make demo-offline
```

`make vision-template` crea `data/raw/images/metadata_template.csv` sin afirmar
licencias, consentimiento, ejemplares, sesiones ni fechas. Una persona responsable
debe completar y verificar esos campos antes de copiarlo a `metadata.csv` y entrenar.
El agente multimodal pausa siempre para revisión humana y solo permite descargar DOCX
después de una aprobación explícita. `make eval-rag` mide ranking BM25; no genera
respuestas LLM y marca las etiquetas como no verificadas. `make eval-rag-dense` usa
únicamente el índice y el modelo ya presentes localmente.
`make eval-rag-answers` compara las respuestas con y sin contexto, requiere un proveedor
LLM configurado y no sustituye la revisión manual de citas.
Hasta que se complete y apruebe `configs/rag_threshold.json`, el RAG no genera
respuestas: solo muestra pasajes candidatos para revisión. `make calibrate-rag-threshold`
requiere `eval/rag_threshold_calibration.csv` con casos positivos y negativos verificados
(`question_id, question, expected_support, reviewed_by, reviewed_at`); la recomendación
debe validarse de forma independiente antes de marcar el umbral como aprobado.

El estado de la aplicación no acredita por sí solo el Gate 3/4: siguen pendientes la
aprobación taxonómica, los derechos/metadatos visuales completos, la evaluación de
visión en un test independiente, la revisión experta de las etiquetas RAG y las
pruebas reales de respuestas con y sin proveedor LLM.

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
