# Metodología técnica del módulo RAG

## Pipeline implementado

1. `src/rag/ingestion.py`: manifest allowlist, host oficial, aprobación explícita/licencia verificada, PDF magic, límite de tamaño, SHA-256, detección de duplicados, escritura exclusiva y CSV de errores.
2. `src/rag/extraction.py`: PyMuPDF por página, limpieza conservadora de guiones/cabeceras y estado OCR. No inventa texto. OCR requiere instalar Tesseract y pytesseract; una página de pota queda pendiente.
3. `src/rag/chunking.py`: cl100k_base, fragmentos dentro de página, tamaños 300/500/800, solapamiento 40 y metadatos con procedencia.
4. `src/rag/embeddings.py`: adaptador Sentence Transformers con BAAI/bge-m3 y multilingual-e5; Chroma persistente opcional. Carga solo al invocarse; comparar modelos requiere hardware, pesos descargados y evaluación etiquetada.
5. `src/rag/retriever.py`: BM25 léxico, adaptador denso, Reciprocal Rank Fusion, filtros exactos y abstención por puntaje combinado. Reranker no está implementado.
6. `src/rag/chain.py`: LCEL y salida Pydantic; verificación posterior requiere que chunk, doc, página y cita literal existan en el resultado recuperado.
7. `src/rag/safety.py`, `memory.py`: patrones básicos de inyección, control de dominio, vigencia y memoria efímera aislada por sesión.

## Reproducibilidad y límites

Preparación: `uv sync --extra corpus`; después `uv run python -m src.rag.extraction` y `uv run python -m src.rag.chunking`. El índice denso requiere `uv sync --extra rag`, modelos/pesos y ejecutar `make index-rag`. La instalación de modelo puede requerir red y varios GB de disco; no se hizo para evitar una descarga pesada no necesaria para auditar la lógica.

El umbral RRF actual es una configuración inicial, no un umbral calibrado estadísticamente. Evaluar ranking mediante `src/rag/evaluation.py`; las métricas solo tienen significado si se verifican etiquetas y se ejecuta el corpus real. No se reportan métricas reales de recuperación o respuesta en este entregable. El prototipo de UI es lexical y muestra pasajes, sin LLM configurado, para no simular una respuesta generada.
