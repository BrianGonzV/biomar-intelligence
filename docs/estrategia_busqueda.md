# Estrategia de búsqueda bibliográfica — Integrante 3

**Versión:** 1.0 · **Fecha de consulta:** 30-11-2026 · **Alcance:** base científica RAG/LLM para un piloto académico de consulta de desembarques y documentos pesqueros de Piura.

## Fuentes

Las búsquedas se ejecutan por separado en Scopus, Web of Science, IEEE Xplore,
ScienceDirect, Google Scholar y Semantic Scholar. Para identificar la versión
primaria se resuelve el DOI al sitio editorial/conferencia, ACL Anthology, NeurIPS,
ICLR/OpenReview o arXiv del autor; para documentos locales se priorizan IMARPE,
PRODUCE, El Peruano, GORE/DIREPRO y la Plataforma Nacional de Datos Abiertos.
Los buscadores sirven para localizar, no para validar por sí solos.

## Cadenas de búsqueda (inglés y español)

1. `("retrieval-augmented generation" OR RAG) AND (scientific OR fisheries OR fisheries management)`
2. `("large language model" OR LLM) AND (scientific question answering OR domain-specific)`
3. `("hybrid retrieval" OR BM25) AND dense retrieval AND RRF`
4. `("multilingual embeddings" OR multilingual-e5 OR BGE-M3) AND retrieval`
5. `("RAG evaluation" OR faithfulness OR citation accuracy) AND benchmark`
6. `("LLM agents" OR ReAct OR tool use) AND scientific information retrieval`
7. `("indirect prompt injection" OR RAG security) AND retrieved documents`
8. `("generación aumentada por recuperación" OR RAG) AND (pesca OR ciencias marinas)`
9. `(IMARPE OR PRODUCE) AND ("guía de identificación" OR ficha técnica OR norma pesquera)`
10. `Piura desembarque mensual puerto especie DIREPRO metadatos`

**Palabras clave:** retrieval-augmented generation, LLM, agentes, recuperación
híbrida, BM25, Reciprocal Rank Fusion, embeddings multilingües, citas,
faithfulness, evaluación, prompt injection, pesquerías, desembarque, IMARPE,
PRODUCE, vigencia normativa, especies hidrobiológicas.

## Criterios de selección

- **Inclusión:** publicación primaria con texto completo o metadatos editoriales
  verificables; describe método/datos/evaluación; idioma español o inglés;
  relevante a RAG, búsqueda, embeddings, seguridad o datos pesqueros peruanos.
- **Exclusión:** duplicados; material promocional como evidencia de rendimiento;
  DOI que no resuelve o metadatos inconsistentes; páginas de terceros sin fuente
  primaria; normas sin autoridad, fecha o documento identificable; versiones
  normativas derogadas presentadas como actuales.
- **Periodo:** 2018–2026 para el estado reciente de LLM/RAG y seguridad; incluir
  publicaciones fundacionales anteriores (por ejemplo, fusión de rangos 2009)
  cuando sean el origen del método. Documentación pesquera institucional se
  selecciona por pertinencia y vigencia, no por fecha mínima.
- **Calidad:** prioridad a artículos revisados por pares y proceedings; los
  preprints se rotulan como tales. Registrar límites de transferencia al
  dominio local; no trasladar métricas de otro benchmark como resultados de
  BioMar.

## Verificación de DOI y referencias

1. Resolver el DOI mediante doi.org y corroborar título, autores, año y venue
   en el editor/proceedings.
2. Comparar con Crossref/OpenAlex solo como verificación secundaria; registrar
   URL primaria y fecha de consulta.
3. Para arXiv, anotar versión y no inventar venue si no aparece en la fuente.
4. Para informes institucionales, comprobar autores, editor, fecha, identificador
   permanente y licencia/condición de uso en el repositorio oficial.
5. Exportar la referencia desde el sitio/editor a Zotero; almacenar DOI/URL,
   adjuntar PDF solo si su licencia lo permite y etiquetar tipo/estado. No hay
   biblioteca Zotero compartida disponible en este repositorio; quedan los
   archivos BibTeX y la matriz para importar, sin declarar una importación real.

## Registro de búsqueda

Las referencias primarias verificadas y el resultado de la revisión se registran
en `docs/matriz_antecedentes.md` y `docs/antecedentes_rag.bib`. La fecha de
consulta es la fecha de corte de esta versión. Las entrevistas y búsquedas
académicas con cuenta institucional permanecen como actividad humana pendiente.
