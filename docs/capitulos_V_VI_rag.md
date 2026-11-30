# Capítulos V y VI — componente RAG (borrador técnico)

**Estado:** redacción del módulo del Integrante 3; requiere armonización con capítulos y objetivos oficiales del equipo. No contiene resultados de usuarios ni métricas experimentales locales.

## Capítulo V. Desarrollo metodológico

### Arquitectura documental

El pipeline separa adquisición controlada, extracción paginada, fragmentación, indexación y generación. `manifest.csv` mantiene procedencia, licencia, checksum, fecha y estado. El downloader solo permite dominios IMARPE explícitos, filas verificadas/aprobadas, HTTPS, PDF, máximo de bytes y escritura exclusiva. Los fallos se registran; archivos existentes no se sobrescriben.

### Extracción y fragmentación

PyMuPDF extrae texto página por página y escribe JSONL con identificador documental, página, título, método y estado. Se normalizan saltos de línea y guiones de partición; se eliminan líneas de borde repetidas solo por frecuencia. Páginas sin texto se etiquetan para OCR; una página del artículo de pota queda pendiente. `chunking.py` usa cl100k_base y configuraciones 300, 500 y 800 tokens, solapamiento de 40 y límite por página. Cada chunk conserva `doc_id`, `page_number`, `source`, tipo, especie, sección y vigencia.

### Recuperación y modelos

La recuperación lexical se implementa con BM25; el adaptador denso es opcional y permite Sentence Transformers (BGE-M3 o multilingual-e5) con persistencia Chroma. Reciprocal Rank Fusion combina rankings y se aplican filtros de metadatos. El umbral inicial aún no está calibrado; no se declara superioridad entre embeddings. Indexación reproducible: `make index-rag` tras instalar el extra y descargar pesos. Sin esas dependencias, el prototipo opera lexicalmente.

### Generación, citas y seguridad

El proveedor LLM se selecciona con variables de entorno (OpenAI u Ollama), nunca se fija una clave en código. La cadena LCEL usa Pydantic para estructurar respuesta, afirmaciones y citas. El post-verificador comprueba chunk, documento, página y literal de la cita; si no valida evidencia, marca abstención. Esto comprueba correspondencia literal y localización, no entailment semántico completo. La memoria de chat es efímera, por sesión y limitada; no guarda en disco. Filtros de dominio e inyección son defensas básicas, no garantía de seguridad.

### Evaluación diseñada

`eval/rag_preguntas_semilla.csv` y `eval/rag_eval.csv` contienen preguntas respaldadas por el corpus y controles negativos. `ranking_metrics` calcula Hit@k, Recall@k, MRR y nDCG; deben ejecutarse con IDs esperados verificados por especialista. Comparación sin/con RAG, fidelidad, cobertura, exactitud de citas, rendimiento BGE/mE5, memoria y tiempos no se reportan: falta evaluación anotada y ambiente/modelo. Fixtures prueban lógica, no calidad del sistema con usuarios.

## Capítulo VI. Resultados y discusión (estado honesto)

Los resultados verificables son operativos: dos PDFs descargados con licencia confirmada y SHA-256; 154 páginas en total; extracción con texto en 153, una pendiente de OCR; tres configuraciones de chunking (300/500/800) generadas. La cantidad de chunks consta en archivos JSONL y puede regenerarse con el comando documentado. Se construyeron interfaces separadas para Asistente y Límites/ética.

No se dispone de resultados de Recall/MRR/nDCG, comparación de embeddings, evaluación de respuestas, pruebas de especialistas o tiempo/memoria de índices. Tampoco se demuestra que las respuestas generadas sean fieles semánticamente o que el sistema mejore decisiones. La UI muestra solo pasajes cuando no se configura LLM. La evaluación futura debe reportar consultas, versión de corpus/chunk/prompt/modelo, resultados individuales, errores y valoración humana. El capítulo integrado debe enlazar objetivos oficiales y resultados de los otros integrantes antes de establecer conclusiones del proyecto.
