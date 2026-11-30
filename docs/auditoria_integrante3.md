# Auditoría inicial — Integrante 3 (LLM, RAG y base científica)

**Fecha:** 30 de noviembre de 2026  
**Rama creada:** `feature/rag-integrante-3`  
**Documento rector consultado:** `C:/Users/Usuario/Downloads/PLAN_MAESTRO_BioMar_Intelligence.md` y PDF asociado. La matriz completa del prompt pegado también se tomó como requisito.  
**Estado del árbol al iniciar:** había modificaciones y archivos sin seguimiento del trabajo del Integrante 2. Se conservan íntegros; no se limpió ni se cambió su contenido para crear esta rama.

## Hallazgo ejecutivo

El repositorio no contiene módulos `src/rag/`, `src/llm/` o `src/agents/`, corpus documental PDF, manifiesto, extracción paginada, chunks, vector store, prompts versionados, chat, evaluador RAG ni verificador de citas. La dependencia directa LangGraph está instalada para el Escenario 2 tabular existente; `langchain-core` aparece transitivamente en el lock. Pydantic está disponible. No se declaran LangChain integrado/proveedor de chat, PyMuPDF, pdfplumber, OCR, BM25, sentence-transformers, FAISS, Chroma o Qdrant.

`src/core/escenario_ml.py` implementa otro objetivo: pronóstico tabular, monitoreo, TF-IDF sobre el pequeño CSV local de vedas y síntesis determinista. Sus fragmentos contienen texto y URL, pero no forman un RAG científico general, no gestionan páginas ni vigencia normativa completa, y no generan texto con LLM. Se preservará como funcionalidad existente.

La app actual presenta los paneles tabulares y de visión/mapas en `app.py`; no tiene las páginas Asistente o Límites y ética. `docs/antecedentes_ml.bib` y `docs/antecedentes_vision.bib` contienen referencias candidatas de otras responsabilidades, aún deben verificarse antes de usarse en la matriz consolidada. En `data/raw/` hay CSV de vedas y clima y punteros DVC, pero no documentación científica en PDF. No se encontraron actas/entrevistas, permisos de corpus, Zotero compartido ni documento Word con capítulos I–VIII.

## Repositorio y herramientas inspeccionadas

- `git status --short` y rama: `feature/vision-integrante-2`, con archivos de Integrante 2 sin commit. Se creó `feature/rag-integrante-3` en el mismo HEAD sin descartar ni sobrescribir archivos. No hay commits ni push.
- `pyproject.toml` / `uv.lock`: `langgraph`, Pydantic y scikit-learn declarados; `langchain-core` transitorio. No aparecen dependencias de extracción PDF, embeddings o bases vectoriales. Hay extras opcionales de visión del Integrante 2.
- `app.py`: radio de navegación existente; importa paneles de tabular y visión. No hay chat o ética.
- Directorios consultados: `src/`, `configs/`, `data/`, `docs/`, `eval/`, `tests/`. No existe `src/rag`, `src/llm` ni `src/agents`; `data/` no tiene `corpus`, `corpus_text` ni `corpus_chunks`.
- Pruebas existentes: ingesta, esquemas, viabilidad, features, baseline, geografía, monitoreo/dashboard, robustez ML y visión. No hay pruebas RAG/LLM.
- Fuentes del Integrante 1: `data/raw/vedas.csv`, `docs/antecedentes_ml.bib`, `docs/matriz_filas_integrante1.md`, `docs/informe_datos_ml_cap5_7.md`.
- Fuentes del Integrante 2: `docs/antecedentes_vision.bib`, `docs/matriz_antecedentes_vision.md`, `docs/informe_final_integrante2.md`. Este último confirma que la visión no tiene imágenes autorizadas/modelo/métricas, pero eso no bloquea RAG documental.
- Contratos existentes: `pronosticar_desembarque` en `src/ml/pronostico.py`; estado visual Pydantic en `src/vision/schemas.py`; grafo `escenario_ml` en `src/core/escenario_ml.py`. No se modificará el grafo general del Integrante 4.

## Matriz inicial de tareas

Estados usados: **COMPLETADO Y VERIFICADO**, **IMPLEMENTADO, PERO NO VERIFICADO**, **PARCIAL**, **PENDIENTE**, **BLOQUEADO POR RECURSOS EXTERNOS**. Esta es la línea base anterior a implementar Integrante 3.

| ID | Estado inicial | Evidencia observada / brecha |
|---|---|---|
| E1-P3-01 | PENDIENTE | No existe `docs/estrategia_busqueda.md` ni protocolo Zotero. |
| E1-P3-02 | PARCIAL | Bibliografías ML/CV de otros integrantes; no se encontró antecedente RAG verificado para esta responsabilidad. |
| E1-P3-03 | PENDIENTE | No existe `docs/matriz_antecedentes.md` consolidada ni indicador verificado del problema. |
| E1-P3-04 | BLOQUEADO POR RECURSOS EXTERNOS | No hay entrevistas/actas; se pueden preparar instrumentos, la entrevista real requiere participante. |
| E1-P3-05 | BLOQUEADO POR RECURSOS EXTERNOS | No hay proceso real descrito por usuario/especialista. Puede modelarse propuesta, pero el mapa del proceso real necesita validación. |
| E1-P3-06 | PARCIAL | Hay capítulos de datos/ML; no existe introducción consolidada con objetivo del proyecto verificado. |
| E1-P3-07 | PARCIAL | CSV `data/raw/vedas.csv` y fuentes enlazadas en informes; no hay inventario documental ni fichas completas. |
| E1-P3-08 | PENDIENTE | No hay `data/corpus/manifest.csv` ni descargas controladas. |
| E1-P3-09 | PENDIENTE | No hay extracción PDF ni JSONL por página. |
| E1-P3-10 | PENDIENTE | No hay set semilla de preguntas RAG con evidencia. |
| E1-P3-11 | PENDIENTE | No hay prompt versionado para el asistente. |
| E2-P3-01 | PENDIENTE | Sin chunks/documentos y sin `src/rag/chunking.py`. |
| E2-P3-02 | PENDIENTE | Sin modelos de embeddings, índice vectorial o `make index-rag`. |
| E2-P3-03 | PARCIAL | Escenario 2 tabular usa TF-IDF de vedas; no es recuperación BM25+densa con RRF ni conserva citas por página. |
| E2-P3-04 | PENDIENTE | No hay `eval/rag_eval.csv`. |
| E2-P3-05 | PENDIENTE | No hay métricas Hit/Recall/MRR/nDCG ni ablaciones RAG. |
| E2-P3-06 | PENDIENTE | No hay cliente LLM configurable. LangGraph presente no equivale a cliente/proveedor LLM. |
| E2-P3-07 | PENDIENTE | No existe `configs/prompts/`. |
| E2-P3-08 | PARCIAL | Pydantic está en dependencias, pero no hay esquemas/citas estructuradas ni validación referencial. |
| E2-P3-09 | PENDIENTE | No hay cadenas LCEL RAG ni pruebas. |
| E2-P3-10 | PARCIAL | Documentación ML/CV aporta teoría parcial; faltan capítulo II y diseño experimental RAG. |
| E2-P3-11 | PENDIENTE | No hay datasheet de corpus. |
| E3-P3-01 | PENDIENTE | No hay conexión entre retriever documental y LLM. |
| E3-P3-02 | PENDIENTE | Sin verificador de citas. |
| E3-P3-03 | PENDIENTE | Sin memoria de chat/sesiones. |
| E3-P3-04 | PENDIENTE | Sin ejecución con/sin RAG ni corpus/modelo. |
| E3-P3-05 | PENDIENTE | Sin evaluación de rechazo por ausencia de evidencia. |
| E3-P3-06 | PENDIENTE | Sin pruebas de inyección documental. |
| E3-P3-07 | PENDIENTE | Sin taxonomía de fallas ni vigencia mostrada en citas. |
| E3-P3-08 | PENDIENTE | No existe herramienta `buscar_ficha_especie`. |
| E3-P3-09 | PENDIENTE | No existen páginas Asistente o Límites y ética. |
| E3-P3-10 | PENDIENTE | No hay guardrails jurídicos/administrativos ni pruebas adversariales. |
| E3-P3-11 | PARCIAL | Informes de Integrantes 1 y 2; falta capítulo RAG evaluado. |
| E4-P3-01 | PENDIENTE | Sin resultados RAG ni análisis de errores. |
| E4-P3-02 | PENDIENTE | Existe plantilla de Escenario 1 de visión; no existe Escenario 3 documental. |
| E4-P3-03 | PARCIAL | Bibliografías y citas de proyecto disponibles; no existe bibliografía RAG consolidada/validada punto por punto. |
| E4-P3-04 | PENDIENTE | No se encontraron conclusiones basadas en resultados RAG. |
| E4-P3-05 | BLOQUEADO POR RECURSOS EXTERNOS | No están disponibles capítulos de los cuatro integrantes, carátula y plantilla final UNT para integrar el Word fielmente. |
| E4-P3-06 | PENDIENTE | Sin anexos del corpus/evaluación RAG. |
| E4-P3-07 | BLOQUEADO POR RECURSOS EXTERNOS | No está definido el contenido integrado ni hay resultados/demostración final; preparar una presentación con resultados requeriría evidencia de los demás integrantes. |
| E4-P3-08 | BLOQUEADO POR RECURSOS EXTERNOS | No se proporcionaron autores/revisores/fechas aprobados; se puede crear formato, no asignar autorías ficticias. |
| E4-P3-09 | PENDIENTE | No hay análisis del módulo contra NIST AI RMF / AI 600-1. |
| E4-P3-10 | PARCIAL | `docs/manual_tecnico.md` cubre datos/ML/visión; faltan instalación/configuración/manual RAG. |
| E4-P3-11 | BLOQUEADO POR RECURSOS EXTERNOS | Se requiere capítulo/cifras del Integrante 4 y su revisión/aprobación responsable. |

## Plan incremental

1. **Etapa 1:** fuentes primarias y bibliografía verificadas; estrategia e instrumentos; inventario/manifiesto y pipeline de ingesta, extracción, chunks; prompt y preguntas solo con evidencia disponible.
2. **Etapa 2:** chunking reproducible, retriever modular, evaluación automatizada. Los modelos externos se mantienen opcionales y el benchmark real se bloquea si no hay corpus autorizado o infraestructura suficiente.
3. **Etapa 3:** capa LLM sin secretos, salida Pydantic, verificador, memoria aislada, guardrails y UI; comportamiento explícito sin proveedor/documentos.
4. **Etapa 4:** análisis/resultados únicamente de ejecuciones reales; plantillas de evidencia para actividad humana; secciones Word/PPT se preparan solo con materiales aprobados disponibles.

La evidencia generada con fixtures sintéticos verifica lógica de código, nunca se presentará como evaluación documental del corpus real.

## Estado actualizado tras implementacion (2026-11-30)

La tabla anterior es la linea base inicial. Esta tabla registra el estado efectivo y prevalece para la entrega actual.

| ID(s) | Estado efectivo | Evidencia / limite |
|---|---|---|
| E1-P3-01 | COMPLETADO Y VERIFICADO | `docs/estrategia_busqueda.md`. No se declara biblioteca Zotero creada. |
| E1-P3-02, E1-P3-03 | COMPLETADO Y VERIFICADO | `docs/antecedentes_rag.bib`, `docs/matriz_antecedentes.md`; referencias y limites documentados. |
| E1-P3-04 | BLOQUEADO POR RECURSOS EXTERNOS | Guion, consentimiento y actas en `docs/entrevistas/`; no hay entrevistas ni aprobacion institucional. |
| E1-P3-05 | PARCIAL | `docs/mapa_proceso.mmd` y `.png` muestran propuesta, no procedimiento real validado. |
| E1-P3-06 | PARCIAL | Introduccion de trabajo; objetivo oficial debe cotejarse con el equipo y plan rector. |
| E1-P3-07, E1-P3-08 | COMPLETADO Y VERIFICADO | Inventario y manifest de 2 PDFs con derechos verificados, checksum y procedencia. |
| E1-P3-09 | PARCIAL | Extraccion: 153/154 paginas con texto; una pagina marcada OCR pendiente. |
| E1-P3-10 | PARCIAL | Set de 20 preguntas; etiquetas requieren revision experta. |
| E1-P3-11 | COMPLETADO Y VERIFICADO | Prompt versionado en `configs/prompts/sistema_v0.md`. |
| E2-P3-01 | COMPLETADO Y VERIFICADO | Chunk configs 300/500/800: 474/322/232 filas; pagina preservada. |
| E2-P3-02 | PARCIAL | Adaptadores BGE-M3/mE5 y Chroma + `make index-rag`; pesos no descargados ni comparados. |
| E2-P3-03 | PARCIAL | BM25, RRF y filtros; umbral inicial sin calibrar, sin reranker. |
| E2-P3-04, E2-P3-05 | PARCIAL | Set y metricas implementados; no se reporta evaluacion real del corpus. |
| E2-P3-06, E2-P3-07 | PARCIAL / COMPLETADO | Cliente configurable; proveedor requiere credenciales locales. Prompt completo. |
| E2-P3-08, E2-P3-09 | PARCIAL | Pydantic/LCEL y localizacion literal; no prueba entailment completo ni se ejecuto LLM. |
| E2-P3-10, E2-P3-11 | PARCIAL / COMPLETADO | Metodologia y datasheet redactados; armonizacion/revision del equipo pendiente. |
| E3-P3-01, E3-P3-02 | PARCIAL | Cadena RAG y verificador; falta entailment granular y pruebas con LLM real. |
| E3-P3-03 | PARCIAL | Memoria efimera por sesion; no integra estado global ML/vision. |
| E3-P3-04 | PENDIENTE | Comparacion sin/con RAG requiere proveedor y anotacion. |
| E3-P3-05, E3-P3-06 | PARCIAL | Casos negativos y tests logicos; sin tasa real ni PDF malicioso probado. |
| E3-P3-07 | PARCIAL | Taxonomia y vigencia basica; corpus no contiene normas. |
| E3-P3-08 | PARCIAL | `buscar_ficha_especie` implementada; catalogo/filtros por especie requieren curacion. |
| E3-P3-09, E3-P3-10 | PARCIAL | Pantallas y guardrails lexicales; falta prueba de usuario y cobertura exhaustiva. |
| E3-P3-11 | PARCIAL | `docs/capitulos_V_VI_rag.md`; resultados medidos ausentes. |
| E4-P3-01, E4-P3-02, E4-P3-03, E4-P3-06, E4-P3-09 | PARCIAL | Taxonomia, escenario, referencias, anexos y mapeo NIST disponibles; requiere validacion experta/formal. |
| E4-P3-04 | BLOQUEADO POR RECURSOS EXTERNOS | Sin objetivos oficiales/resultados integrados de los otros modulos. |
| E4-P3-05, E4-P3-07, E4-P3-08, E4-P3-11 | BLOQUEADO POR RECURSOS EXTERNOS | Informe/PPT conjunto, autores, aprobacion y auditoria integrada dependen de materiales de integrantes 1/2/4. |
| E4-P3-10 | PARCIAL | Manuales RAG preparados; falta ensayo con modelo y credenciales. |

### Verificacion ejecutada

- Suite: `uv run pytest -q --basetemp=tests/.tmp-pytest-integrante3`: 63 passed, 1 skipped. El primer intento sin basetemp fallo por PermissionError en el temporal global de Windows; con temp en workspace paso.
- Tests RAG: `uv run pytest tests/test_rag.py -q --basetemp=tests/.tmp-rag`: 9 passed.
- Lint: `uv run ruff check src/rag src/llm src/ui/rag.py tests/test_rag.py`: All checks passed.
- `uv run python -m src.rag.chunking`: regenero 474, 322 y 232 chunks.
- Advertencias de LangSmith/sklearn en suite existente no impidieron pruebas.

No se hicieron commits ni push. No se descartaron cambios preexistentes de Integrante 2.
