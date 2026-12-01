# BioMar Intelligence

## Ejecutar la aplicación

Desde la raíz del proyecto, inicia la aplicación con `uv`:

```powershell
uv run streamlit run app.py --server.address 127.0.0.1
```

Si usarás el entorno virtual existente en `.venv`, actívalo y ejecuta:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py --server.address 127.0.0.1
```

En un clon nuevo, instala primero las dependencias del proyecto:

```powershell
uv sync --locked --extra rag --extra corpus --extra vision --group dev
```

## Imágenes para el modelo visual

Descarga [`darwin_core_archive.zip`](https://drive.google.com/file/d/1IPTMgsU1rsH6gWwlzgQ5F2yy857IlISH/view?usp=drive_link) y descomprímelo dentro de `data/raw/images/`. La estructura resultante debe incluir:

```text
data/
└── raw/
    └── images/
        └── darwin_core_archive/
            └── manifest-darwin-core.csv
```

El proyecto espera ese manifiesto y las imágenes bajo `data/raw/images/`. El archivo proporciona material para preparar el conjunto visual; antes de entrenar, revisa los metadatos, las etiquetas y las condiciones de uso de las imágenes. La clasificación es experimental y no constituye una identificación taxonómica oficial.

## Acerca del proyecto

BioMar Intelligence es un prototipo académico en Streamlit que integra herramientas para apoyar la revisión de información pesquera:

- Exploración de desembarques y pronóstico mensual regional para Piura.
- Clasificación visual experimental de concha de abanico, merluza, pota y jurel.
- Búsqueda en un corpus acotado de documentos científicos y técnicos mediante RAG.
- Asistente con Gemini y herramientas locales coordinadas por LangGraph, con trazas y revisión humana.

El sistema separa observaciones, predicciones, sugerencias visuales y evidencia documental. No sustituye a especialistas ni debe usarse para decisiones oficiales, regulatorias o de cumplimiento.

## Datos y configuración

Los datos tabulares de la entrega están disponibles en la [entrega de datos de GitHub](https://github.com/BrianGonzV/biomar-intelligence/releases/tag/datos-piura-2026-07). Para reconstruir los datos procesados, coloca `piura_desembarque_2026-07.csv` en `data/raw/` y ejecuta:

```powershell
uv run python -m src.data.ingest_tabular
uv run python -m src.data.monitoreo
```

El chatbot requiere una clave de Gemini. Copia `.env.example` a `.env` en la raíz y configura `GOOGLE_API_KEY` localmente. No incluyas claves en Git. Las consultas y los pasajes recuperados se envían a Google cuando se utiliza el chatbot; la API no recibe imágenes ni realiza la clasificación visual.

## Resultados y limitaciones

En la evaluación reportada, el pronóstico Random Forest obtuvo un MAE de 3.698,34 TMB en test, frente a 3.882,09 TMB del baseline estacional; la diferencia no fue concluyente. El clasificador visual obtuvo macro-F1 de 0,838 y accuracy de 0,928 en su split de prueba. BM25 alcanzó Hit@5 de 0,923 en 13 consultas con etiquetas de relevancia. Son resultados experimentales y no acreditan desempeño operativo ni generalización a otros datos o condiciones.

El agente permite aprobar, corregir o rechazar su propuesta. Verifica las fuentes y revisa las respuestas; las citas y métricas automáticas no reemplazan la evaluación humana.

## Validación

```powershell
uv run pytest -q
uv run ruff check
uv run python -m src.rag.benchmark
```

Para comparar respuestas del chatbot con y sin RAG, configura `GOOGLE_API_KEY` y ejecuta `uv run python -m src.rag.answer_benchmark`. Esta evaluación puede realizar hasta 40 llamadas a Gemini.

## Documentación

- [Informe final](docs/informe_final.md): metodología, implementación, resultados y conclusiones.
- [Manual de usuario](docs/manual_usuario.md).
- [Manual técnico](docs/manual_tecnico.md): instalación, configuración, datos y experimentos.
- [Model card de visión](docs/model_card_vision.md): clases, particiones, métricas y límites.
- [Datasheet de imágenes](docs/datasheet_imagenes.md): inventario, licencias y particiones.
