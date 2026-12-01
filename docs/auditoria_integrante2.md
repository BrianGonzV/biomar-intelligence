<<<<<<< HEAD
# Auditoría inicial y plan de ejecución — Integrante 2

> **Snapshot histórico:** esta auditoría precede la incorporación local de las
> 376 fotografías y no representa el estado actual del dataset. Consultar
> [datasheet de imágenes](datasheet_imagenes.md),
> [inventario](inventario_imagenes.md) y
> [estado del Gate 3](pruebas/gate_3_estado.md) para el estado vigente.

**Alcance:** visión artificial y mapas de BioMar Intelligence, auditado contra el prompt maestro del Integrante 2 y el estado actual del repositorio. Esta auditoría distingue presencia de archivos de funcionalidad ejecutable y no supone fotografías, etiquetas, permisos, verificaciones o resultados no disponibles.

**Rama de trabajo:** `feature/vision-integrante-2`, creada desde `main` después de comprobar el estado de Git. Al iniciar la auditoría, el único cambio local previo era `FUNCIONALIDADES_DESARROLLADAS.md`, generado en la tarea anterior y conservado sin alterar.

## Diagnóstico ejecutivo

- El repositorio sí tiene base de análisis geográfico: `src/geo/loaders.py`, `data/geo/puertos.csv`, `data/geo/piura.geojson` y un panel de mapa en `src/ui/dashboard_ml.py`. La página muestra puntos con desembarques y su volumen; no existe una aplicación cartográfica con coropletas, capas, comparación de puertos, animación, columnas 3D o exportación de imagen.
- No existe `src/vision/`, página de identificación visual, modelo visual, pipeline de entrenamiento de imágenes, contrato `identificar_especie`, evaluación CV, calibración, Grad-CAM ni pruebas específicas de visión.
- No se encontraron fotografías ni `metadata.csv` de visión. Los directorios `data/raw/images/`, `eval/vision/` y `pages/` no están implementados en el inventario actual. No es posible entrenar o evaluar modelos ni informar métricas de visión con los materiales disponibles.
- `pyproject.toml` no declara PyTorch, Torchvision, Albumentations, timm, Label Studio/CVAT, ONNX ni herramientas de hash perceptual. La instalación inicial con `uv` estaba en curso al redactarse este informe; no se ha acreditado disponibilidad de GPU ni se declara una plataforma de anotación.
- La única capa geográfica disponible contiene ubicaciones públicas con fuentes citadas, una coordenada atribuida a ANA, ubicaciones no georreferenciadas y el límite departamental referencial. Se conserva su procedencia y no se rellenan coordenadas faltantes.
- La matriz de tareas a continuación es una línea base documental. Los estados pueden cambiar al implementar herramientas reproducibles; los insumos que requieren actividad humana o datos reales seguirán bloqueados hasta que exista evidencia.

## Archivos y contratos que deben conservarse

- `app.py`: navegación y configuración global de Streamlit. Nuevos paneles deben integrarse de forma compatible.
- `src/geo/loaders.py`, `data/geo/puertos.csv` y `data/geo/piura.geojson`: loaders y datos geográficos existentes; ampliar sin duplicar la carga ni atribuir más precisión de la documentada.
- `src/ui/dashboard_ml.py` y `src/ui/charts.py`: filtros compartidos, paneles vigentes y visualizaciones. Evitar cambios que rompan selección persistente y contratos de sus callbacks.
- `src/data/`, `src/ml/` y `src/core/`: propiedad funcional existente de datos/ML y escenario; no alterar salvo integración estrictamente necesaria.
- `data/splits/ml_split.json`, `eval/ml/`, `dvc.yaml`, `dvc.lock`, tests y documentación existente: conservar los resultados/tablas del Integrante 1 y su test temporal reservado.
- `pyproject.toml` y `uv.lock`: ajustar de forma deliberada cuando una dependencia nueva sea realmente necesaria; fijar compatibilidad con la versión de Python soportada.

## Matriz de tareas del Integrante 2

Estados: **COMPLETADO**, **PARCIAL**, **PENDIENTE**, **BLOQUEADO**. Para esta línea base no hay tareas CV completas y verificadas. “Bloqueado” indica dependencia real de datos, validación externa, infraestructura o coordinación; no implica que no se pueda preparar código auxiliar.

| ID | Tarea | Estado | Archivo o evidencia | Problema detectado | Acción |
|---|---|---|---|---|---|
| E1-P2-01 | Inventario de fuentes/licencias de imágenes | PENDIENTE | `docs/inventario_datos_tabulares.md` solo cubre datos tabulares | No hay inventario de imágenes ni procedencia por imagen | Crear inventario, criterios de licencia y registro de metadatos; verificar fuentes antes de adquirir imágenes |
| E1-P2-02 | Protocolo de captura y consentimiento | PENDIENTE | No se encontró protocolo ni formato | No hay consentimiento ni campaña documentada | Preparar guía y formato de consentimiento en blanco; obtener aprobación y firma fuera del código |
| E1-P2-03 | Clases piloto y criterios taxonómicos | PENDIENTE | `src/ml/features.py` tiene especies del piloto de desembarques | Esas especies no constituyen una taxonomía visual validada; falta clase no identificable | Crear `configs/clases.yaml` como propuesta explícita pendiente de especialista, con criterios y ambigüedades sin fingir aprobación |
| E1-P2-04 | Campaña inicial ≥150 fotos y metadatos | BLOQUEADO | No existe `data/raw/images/` ni metadatos visuales | No hay fotografías reales; prohibido simularlas | Preparar directorios, esquema/validador y plantilla; registrar conteo real como cero solo tras inspección de fuentes de datos del repo |
| E1-P2-05 | Herramienta de anotación | PENDIENTE | No se encontró configuración Label Studio/CVAT | Falta taxonomía y dataset; dependencias no declaradas | Preparar plantilla de proyecto/exportación y guía; escoger servicio local reproducible compatible |
| E1-P2-06 | Doble anotación y Cohen's Kappa | BLOQUEADO | No hay anotaciones | No existe muestra de doble anotación ni anotadores | Implementar cálculo y reporte que exija dos anotaciones reales; no reportar Kappa hasta contar con ellas |
| E1-P2-07 | Limpieza, hash y deduplicación visual | PENDIENTE | No hay pipeline CV | Sin archivos para ejecutar; no hay biblioteca perceptual | Implementar escáner no destructivo de archivos, hash criptográfico, errores de lectura y detección de duplicados revisables |
| E1-P2-08 | Split por grupos sin fuga | BLOQUEADO | `data/splits/ml_split.json` corresponde solo al ML temporal | Faltan IDs de ejemplar/sesión e imágenes | Preparar generador por grupos y prueba de disjunción; generar split solo cuando los grupos sean suficientes |
| E1-P2-09 | Antecedentes científicos verificables | PENDIENTE | `docs/antecedentes_ml.bib` es sobre modelos tabulares | No se encontró búsqueda de literatura de clasificación visual | Investigar artículos con fuentes primarias verificables; no inventar DOI ni resultados |
| E1-P2-10 | Datasheet visual | BLOQUEADO | `docs/datasheet_tabular.md` cubre tabla de desembarques | No hay dataset, distribución, licencias ni consentimientos de fotos | Crear datasheet marcado como dataset no disponible, con campos y vacíos explícitos; actualizar con conteos al ingresar imágenes |
| E1-P2-11 | Costo de error y métricas CV | PARCIAL | `docs/metricas_aceptacion.md` trata ML tabular | No incluye errores taxonómicos, macro-F1, recall CV, calibración ni rechazo | Ampliar sección de visión con definiciones y metas propuestas separadas de resultados medidos |
| E1-P2-12 | Catálogo de visualizaciones | PARCIAL | `docs/ux/catalogo_visualizaciones.md` incluye mapa/tablero existente | No incluye Grad-CAM ni galería de errores, y el mapa avanzado no existe | Extender el catálogo separando funciones actuales, previstas y condicionadas a dataset/modelo |
| E2-P2-01 | Segunda campaña ≥350 fotos, incluida no identificable | BLOQUEADO | Sin fotos ni metadatos | Requiere captura y consentimiento reales | Documentar déficit; no declarar cumplimiento. Mantener herramientas listas para ingestión |
| E2-P2-02 | Auditoría final y Kappa | BLOQUEADO | Sin anotaciones ni aprobación de especialista | Requiere doble anotación y revisión externa | Ejecutar herramienta de concordancia al recibir anotaciones reales y registrar discrepancias |
| E2-P2-03 | Rededuplicación y splits finales | BLOQUEADO | No hay dataset visual | Depende de las tareas de captura, limpieza e IDs de grupo | Repetir detector y generar splits congelados al disponer del inventario final |
| E2-P2-04 | Baselines mayoritario, embeddings+logística y CLIP | BLOQUEADO | No existe módulo/resultado `eval/vision` | Sin imágenes etiquetadas y con stack de visión ausente | Preparar módulos reproducibles, ejecutar solo con split válido y registrar experimentos sin inventar métricas |
| E2-P2-05 | Transfer learning ResNet18 y EfficientNet-B0 | BLOQUEADO | No existe entrenamiento de visión | Faltan imágenes, anotaciones y PyTorch/Torchvision; GPU no verificada | Implementar después de fijar entorno y comprobar dataset; no entrenar con muestras falsas |
| E2-P2-06 | Búsqueda de hiperparámetros | BLOQUEADO | No hay experimentos CV | Sin entrenamiento/validación visual | Comparar configuraciones solo sobre validación independiente y documentar protocolo |
| E2-P2-07 | Evaluación final independiente | BLOQUEADO | `eval/ml/` corresponde a desembarques, no visión | No hay test visual ni `eval/vision/resultados.json` | Crear evaluador y artefacto de esquema; mantener resultados como no disponibles hasta test real |
| E2-P2-08 | Temperature scaling, ECE y rechazo | PENDIENTE | Sin `src/vision/calibration.py` | No existen logits/resultados para ajustar temperatura o umbral | Implementar funciones/contratos y pruebas sintéticas unitarias controladas; umbral se calibrará en validación real |
| E2-P2-09 | Grad-CAM y galería de errores | BLOQUEADO | No existe modelo visual ni galería | Requiere modelo entrenado e imágenes evaluadas | Preparar interfaz modular; producir visualizaciones solo de inferencias reales y revisar shortcut learning |
| E2-P2-10 | Exportación ONNX y latencia | BLOQUEADO | No hay modelo de visión ni mediciones | Faltan modelo, runtime y hardware documentado | Implementar exportación y benchmark condicionado a pesos reales; registrar máquina y entorno |
| E2-P2-11 | Model card y API `identificar_especie` | PENDIENTE | `src/ml/pronostico.py` ofrece contrato solo tabular | No hay contrato visual, modelo, calibración ni metadatos de Grad-CAM | Añadir API visual separada con validación Pydantic y estados, que reporte modelo no cargado explícitamente |
| E2-P2-12 | Mapa v0 | PARCIAL | `src/ui/dashboard_ml.py` y `src/geo/loaders.py` | Mapa existente muestra marcadores de volumen y límite, sin coropleta | Conservar panel y loader; validar geografía y ampliar solo con agregaciones y geometrías que soporten una lectura espacial válida |
| E3-P2-01 | Mapa interactivo completo | PARCIAL | Mapa Plotly actual en panel “Mapa” | Faltan 3D, tiempo animado, comparación, selector, sparklines y descarga de imagen; coropleta requiere polígonos asociados a unidades estadísticas | Planificar capas basadas en datos/geometrías válidos; no aplicar coropleta al límite único de Piura ni sugerir granularidad inexistente |
| E3-P2-02 | Fallback cartográfico offline probado | PARCIAL | GeoJSON local y figura Plotly sin tiles visibles | No existe prueba explícita de aislamiento de red ni evidencia offline | Verificar mapa con red deshabilitada y documentar resultado; evitar mapas base remotos |
| E3-P2-03 | Dashboard de visión | BLOQUEADO | No existe página de visión | Requiere modelo/fotos/referencias visuales | Construir UI con estados vacíos y controles robustos cuando contrato y assets estén definidos |
| E3-P2-04 | Laboratorio CV | BLOQUEADO | `src/ui/dashboard_ml.py` laboratorio es tabular | No hay resultados visuales, matrices ni calibración | Crear panel separado que consuma únicamente `eval/vision/resultados.json` real |
| E3-P2-05 | Robustez de inferencia | PENDIENTE | No existen `tests/test_vision_robustez.py` ni API | No hay función que validar | Implementar validador de imagen/contrato y pruebas de entradas inválidas, MIME, tamaño, corrupción y modelo ausente |
| E3-P2-06 | Casos difíciles fuera de catálogo y calidad | BLOQUEADO | No hay set difícil | Se requieren imágenes reales con etiquetas/condiciones registradas | Preparar formato de protocolo; evaluar y registrar solo casos reales |
| E3-P2-07 | AppTest CV y navegación | PARCIAL | `tests/test_monitoreo_dashboard.py` prueba mapa y persistencia de filtros existentes | No hay panel de visión ni pruebas de estados de carga CV | Añadir AppTest cuando exista la interfaz; mantener regresión de filtros compartidos |
| E3-P2-08 | Reporte visual reproducible | PARCIAL | `src/ml/evidencia.py` produce mapa estático y eval tabular | No existe mosaico Grad-CAM ni figuras CV | Añadir generación para resultados existentes solo tras entrenamiento; no duplicar evidencias tabulares |
| E3-P2-09 | Capítulos V y VI de visión/mapas | PENDIENTE | Informes actuales de datos/ML | No hay método ni resultados CV ejecutados | Redactar método implementado y reportar explícitamente resultados aún no disponibles |
| E3-P2-10 | `eval/agente_tareas_cv.csv` (≥5 casos) | BLOQUEADO | `eval/agente_tareas_ml.csv` cubre consultas tabulares | El agente no integra herramienta visual ni existen imágenes | Crear esquema/casos vacíos de evaluación; completar al integrar identificador y entradas reales |
| E4-P2-01 | Galería final y análisis de errores | BLOQUEADO | Sin resultados CV | Falta test independiente | Generar galerías y análisis tras evaluación; no atribuir métricas por especie inexistentes |
| E4-P2-02 | Escenario 1 documentado | BLOQUEADO | `docs/pruebas/escenario_2.md` es escenario tabular | Falta foto real, integración y traza de visión | Preparar plantilla y registrar escenario al ejecutarlo con evidencia real |
| E4-P2-03 | Prueba física de feria | BLOQUEADO | No hay checklist/evidencias de feria | Requiere espacio, pantalla/proyector y actividad presencial | Preparar checklist y campos para mediciones/fotos; no marcar como realizada |
| E4-P2-04 | Conclusiones del objetivo visual | PENDIENTE | No se encontró resultado de visión | No puede afirmarse desempeño del objetivo | Documentar alcance técnico y conclusiones condicionadas a evidencia de evaluación |
| E4-P2-05 | Manual de usuario visual | PENDIENTE | `README.md` y catálogo no explican interfaz de visión | La página aún no existe | Elaborar manual ligado a interfaz real, capturas y advertencias; no simular capturas |
| E4-P2-06 | Vídeo de 3–5 min | BLOQUEADO | No se encontró `video_demo.mp4` | Requiere aplicación completa, captura y edición humana | Preparar guion; grabación queda pendiente de ejecución humana y demo funcional |
| E4-P2-07 | Datasheet/model card/consentimientos finales | BLOQUEADO | Datasheet/model card solo tabulares; no hay consentimientos | Requiere datos visuales, modelo y autorizaciones | Completar desde dataset y artefactos reales; consentimientos se incorporan solo con autorización válida |
| E4-P2-08 | Prueba de comprensión visual sesión 2 | BLOQUEADO | No hay protocolo/resultados | Requiere usuarios, interfaz terminada y SUS/tareas | Preparar instrumento; ejecutar con usuarios y registrar respuestas reales |
| E4-P2-09 | Póster diseñado y PDF/QR | PENDIENTE | `docs/poster_abstract_ml.md` contiene texto de ML | No hay diseño visual del módulo de visión ni capturas CV | Integrar evidencia real al póster final; no crear QR a un destino inexistente |
| E4-P2-10 | Ensayo de preguntas 1 y 5 | PENDIENTE | `docs/ensayo_sustentacion_ml.md` cubre preguntas de ML | No hay respuestas/evidencia de visión | Preparar respuestas basadas en el estado real y actualizar tras entrenamiento/ensayo |
| E4-P2-11 | Auditoría de cifras del Integrante 3 | PENDIENTE | `docs/auditoria_cifras_ml.md` cubre revisión ML | No se encontró checklist firmado sobre capítulos del Integrante 3 | Revisar cifras contra artefactos originales cuando esos capítulos y artefactos estén disponibles |

## Diagnóstico de arquitectura

La aplicación actual es una sola página Streamlit (`app.py`) con navegación por radio. Los filtros compartidos y las vistas viven en `src/ui/dashboard_ml.py`; `src/ui/charts.py` encapsula gráficos. El mapa de volumen ya utiliza loaders GeoPandas en `src/geo/loaders.py`, que deben ser la única puerta de carga de puertos y límites. La capa de datos y el escenario ML pertenecen a otros módulos y se preservan.

El módulo CV debe incorporarse como paquete aislado `src/vision/`, con módulos para configuración/dataset, anotaciones y validación, deduplicación/splits, transforms, entrenamiento, evaluación, calibración, Grad-CAM, inferencia y exportación. Su API pública debe quedar desacoplada del backend y del UI mediante un resultado Pydantic. La UI puede añadir una página `pages/` o integrar una vista compatible con navegación actual; la opción final debe respetar el estilo de `app.py` y no duplicar filtros. Los mapas se amplían en `src/geo/`/`src/ui/` sin inventar unidades de coropleta ni depender de tiles externos.

La ausencia de datos no impide preparar validadores, estructuras, formatos, contratos, documentación e interfaces de error. Sí impide entrenar, calibrar con evidencia, evaluar, generar Grad-CAM real, reportar resultados finales y demostrar escenarios. La instalación encontró que el proyecto declara `requires-python >=3.12`; la primera creación del entorno seleccionó CPython 3.14.5 y comenzó a descargar el lockfile. Debe comprobarse compatibilidad con el lock antes de considerar reproducibilidad, y verificar el estado efectivo de los paquetes de visión antes de añadir dependencias.

## Plan de ejecución

1. **Auditoría y protección (realizada):** comprobar rama, estado, estructura, módulos, dependencias declaradas, datos geográficos, tests, DVC, app y documentación. Mantener el cambio local preexistente y crear esta matriz antes de tocar funcionalidad.
2. **Herramientas de datos y gobierno:** diseñar clases como propuesta no aprobada, inventario de fuentes/licencias, protocolo/consentimiento, esquema de metadatos, validador de imágenes y guía/configuración de anotación. No descargar datos sin verificar condiciones ni añadir muestras ficticias.
3. **Dataset reproducible:** escaneo de integridad y duplicados no destructivo, captura de discrepancias y cálculo de concordancia, split agrupado por ejemplar/sesión y test anti-fuga. Cuando no haya fotos, pruebas unitarias sobre fixtures sintéticos generados en memoria pueden comprobar la lógica, pero no cuentan como dataset, entrenamiento ni evidencia de especies.
4. **Contratos e infraestructura CV:** aislar dependencias y módulos, definir salida Pydantic, validación de archivo y estados `ok`, `noevaluable`, `fuerade_catalogo`, `modelo_no_cargado` (error técnico separado); añadir funciones de calibración probables y scripts sin artefacto disponible.
5. **Entrenamiento/evaluación condicionados:** baselines, ResNet18, EfficientNet-B0, CLIP/embeddings, tuning, calibración, evaluación en test disjunto, explicación Grad-CAM, exportación ONNX y latencia únicamente cuando haya datos/etiquetas/split y recursos compatibles.
6. **Integración visual:** dashboard de identificación, laboratorio CV, tabla/capas cartográficas verificables, fallback local y manejo de errores. No alterar contratos de ML/RAG/agente sin necesidad de coordinación demostrable.
7. **Validación y entrega:** tests unitarios, integración, AppTest, no-fuga, mapa offline, evidencia de escenarios y documentación final. Las tareas que exigen especialista, consentimiento, usuarios, feria o grabación quedan preparadas pero no se marcan realizadas sin ejecutar esas actividades.

## Registro inicial de validación

- `git branch --show-current`: `feature/vision-integrante-2`.
- `git status --short`: documento `FUNCIONALIDADES_DESARROLLADAS.md` preexistente y no modificado durante esta auditoría.
- `pytest`: primer comando `uv run pytest -q` inició la creación del entorno y descarga de dependencias; el comando aún no había producido un resultado final al momento de esta auditoría. Se repetirá cuando termine la instalación.
- No se afirma entrenamiento, evaluación CV, revisión taxonómica, descarga de imágenes, prueba offline o prueba con usuarios.

## Estado actualizado después de la implementación

La matriz anterior documenta el estado inicial de auditoría; las filas no se
reescribieron mientras se implementaba. Esta actualización es la fuente vigente
para el estado de cada requisito y corrige los diagnósticos iniciales. Un estado
**PARCIAL** significa que hay herramientas o documentos, pero falta su ejecución
o evidencia final. **BLOQUEADO** indica dependencia de datos o intervención
externa. No hay requisitos de visión que puedan marcarse completos con evidencia
final de campo/modelo.

| Grupo | IDs PARCIALES | IDs BLOQUEADOS | IDs PENDIENTES |
|---|---|---|---|
| E1 | P2-01 a P2-03, P2-05 a P2-12 | P2-04 | — |
| E2 | P2-04 a P2-12 (código preparado; no resultados reales) | P2-01 a P2-03 | — |
| E3 | P2-01 a P2-05, P2-07 a P2-10 | P2-06 | — |
| E4 | P2-04, P2-05, P2-07, P2-09, P2-10 | P2-01 a P2-03, P2-06, P2-08, P2-11 | — |

El ID E4-P2-11 requiere revisión del material del Integrante 3; al no estar
disponible como dependencia confirmada en esta ejecución, queda bloqueado. Las
plantillas y formatos E4 indicados como parciales no equivalen a prueba de feria,
prueba con usuarios, vídeo, PDF de póster ni auditoría firmada.

### Validación final de código

- `uv lock --check`: correcto; 313 paquetes resueltos.
- Ruff `check`: correcto en módulos nuevos y editados.
- Ruff `format --check`: correcto después de aplicar formato.
- `uv run pytest -q --basetemp=.pytest-tmp`: **54 passed, 1 skipped, 27 warnings**. El omitido existente depende de un agregado DVC ausente; las advertencias listadas proceden de dependencias LangSmith/scikit-learn.
- `uv run python -m src.vision.prepare`: correcto; dataset vacío (0 registros, 0 válidos, 0 autorizados, 0 pares duplicados).
- No se instalaron ni ejecutaron los extras Torch/ONNX; no hay entrenamiento ni evaluación visual real.

=======
# Auditoría técnica del repositorio — Integrante 2 (Visión y mapas)

| | |
|---|---|
| Proyecto | BioMar Intelligence (Grupo 09), Plan Maestro v3 |
| Repositorio | `https://github.com/BrianGonzV/biomar-intelligence` |
| Fecha de la auditoría | 2026-11-29 |
| Rama y commit auditados | `main` @ `406f819` |
| Modo | Solo lectura. No se modificó ningún archivo del repositorio, no se instalaron dependencias, no se crearon ramas, no se hizo merge ni push. |
| Estado | Guardado en la rama `Celeste2` con autorización expresa. Decisiones 2 a 7 resueltas (ver el final); la 1 sigue abierta. |

## Hallazgos clave

1. **No existe una rama `etapa1` distinta de `main`.** El remoto solo tiene `main` y `data/etapa1`, y ambas apuntan al mismo commit `406f819`. No hay nada que fusionar: `Celeste2` se crea directamente desde `main`.
2. **El repositorio contiene solo el trabajo del Integrante 1.** No hay nada de visión, RAG, LLM, agentes, CI, Docker ni `pages/`. No existe ninguna imagen del dataset ni ningún entregable de la Etapa 1 del Integrante 2.
3. **El mapa actual (v1) funciona, pero solo cubre el 29,5 % del volumen.** Los 6 puertos sin coordenadas concentran 459 887 de 652 620 TMB (70,5 %). Para POTA, el 79,8 % queda fuera del mapa.
4. **Las 40 pruebas existentes pasan y la app arranca**, tanto en un primer entorno de prueba no equivalente como, después, en el entorno bloqueado creado con `uv sync --locked` (pandas 3.1.1, plotly 7.2.0, streamlit 1.67.0, numpy 2.5.5).
5. **Ninguna librería de visión está en `uv.lock`** (torch, torchvision, timm, albumentations, imagehash, Grad-CAM, ONNX). Agregarlas cambiará `uv.lock`, que es dependencia de una etapa DVC del Integrante 1.

---

## 1. Estado general del repositorio

| Aspecto | Resultado |
|---|---|
| Ruta de trabajo | `C:\Users\user\AppData\Local\Packages\sandbox.{79c0646d-…}\AC\biomar-intelligence` (106 caracteres) |
| Rama actual | `main`, igual a `origin/main` |
| Árbol de trabajo | Limpio (0 cambios), sin stash |
| Remoto | `origin` → `https://github.com/BrianGonzV/biomar-intelligence.git` |
| Ramas remotas (verificadas con `git ls-remote`) | `main`, `data/etapa1` (ambas en `406f819`) |
| Etiquetas | `datos-piura-2026-07` → `406f819` |
| Commits | 7, todos de BrianGonzV, 2026-11-28 |
| Archivos versionados | 119 |
| Tu usuario de Git | `celeste1005` (distinto del propietario del repositorio) |
| Fin de línea | `core.autocrlf=true`; `.gitattributes` fija LF para `uv.lock` y varios CSV/JSON/PY |

## 2. Arquitectura actual

Implementado (todo del Integrante 1):

```
app.py                      Streamlit de una sola página; selector lateral "Panel" con 5 vistas:
                            Desembarques, Pronóstico, Laboratorio ML, Mapa, Escenario 2
src/data/                   ingest_tabular, schemas (pandera), viabilidad, monitoreo (agregados + Filtros)
src/ml/                     features, baseline, pipelines, entrenar, pronostico (contrato Pydantic), evidencia
src/geo/loaders.py          cargar_puertos, cargar_limites, puertos_fuera_de_peru, CRS y LIMITE_PIURA
src/ui/charts.py            gráficos Plotly como funciones puras
src/ui/dashboard_ml.py      vistas Streamlit, filtros globales y mapa v1
src/core/escenario_ml.py    grafo LangGraph de 4 nodos:
                            pronostico → (si "estimado") monitoreo → recuperacion (TF-IDF sobre vedas.csv) → sintesis
data/                       raw/ processed/ aggregates/ (DVC), geo/, splits/
eval/                       resultados y evidencias del módulo ML
docs/                       ~35 documentos, todos del Integrante 1
tests/                      8 archivos, 40 pruebas
```

Previsto por el Plan Maestro §2.2 y **ausente**: `src/vision/`, `src/rag/`, `src/llm/`, `src/agents/`, `pages/`, `assets/`, `models/`, `.streamlit/`, `.github/workflows/`, `Dockerfile`, `docker-compose.yml`, `Makefile`, `docs/bitacora.md`, `tests/unit|integration|e2e`, `src/ui/theme.py`, `components.py`, `maps.py`, `layout.py`. Corresponden a los Integrantes 2, 3 y 4.

## 3. Auditoría de `main`

| Commit | Contenido |
|---|---|
| `a046376` | Initial commit |
| `e3632ba` | Estructura base: carpetas, `pyproject.toml`, `uv.lock`, DVC |
| `d2c5393` | Esquema pandera, ingesta, capa geo y documentos de la Etapa 1 |
| `2ff9023` | Ingesta de Piura validada y viabilidad; punteros DVC |
| `167b8ec` | EDA, antecedentes, puertos y bitácora |
| `2ec7476` | **Entrega del Integrante 1** (78 archivos, +10 845 líneas): ML, pronóstico, monitoreo, dashboards, escenario LangGraph, evidencias |
| `406f819` | Documentación de la caché DVC |

Observaciones:

- Los datos pesados no están en Git: `data/raw/piura_desembarque_2026-07.csv`, `data/processed/desembarques.parquet` y `data/aggregates/desembarques_mensuales.parquet` están ignorados y gestionados por DVC. **Existen en el disco** y sus huellas MD5 coinciden con `*.dvc` y `dvc.lock`.
- `.dvc/config` está vacío (sin remoto DVC) y no hay `.dvc/cache`. Los archivos del espacio de trabajo están íntegros, pero `dvc checkout` no podría restaurarlos si se borran. La recuperación documentada es el ZIP de la entrega `datos-piura-2026-07`.
- Directorio local ignorado `src/biomar_intelligence.egg-info/` (residuo de una instalación editable; no afecta al repositorio).

## 4. Auditoría de `etapa1`

- **No existe ninguna rama llamada `etapa1`**, ni local ni remota.
- La rama remota más parecida es `origin/data/etapa1`, que está en `406f819`, idéntica a `main`.
- No se hizo `git fetch`: la verificación del remoto se hizo con `git ls-remote` (solo lectura, sin tocar referencias locales), que confirmó que el remoto sigue igual.
- **Pregunta abierta:** si el Integrante 1 trabaja en una rama `etapa1` que no ha publicado, no es visible desde aquí.

## 5. Diferencias entre ambas ramas

`git diff --stat main origin/data/etapa1` devuelve vacío. No hay commits propios en ninguna de las dos, ni archivos agregados, modificados o eliminados. **No existe riesgo de conflicto entre ellas.**

## 6. Trabajo verificado del Integrante 1

Verificado por mí:

| Elemento | Evidencia |
|---|---|
| Integridad de los datos | MD5 del CSV y del Parquet procesado coinciden con sus punteros DVC; el agregado coincide con `dvc.lock` (`559ecf13…`) |
| Agregado mensual | 4 653 filas · 15 puertos · 169 especies · 55 meses (2022-01 a 2026-07) · columnas `puerto, especie, fecha, toneladas` · 0 duplicados por clave · 1 valor nulo (BACALAO, PDP PRIVADO 4, 2022-04) |
| Capa geo | 15 puertos en `puertos.csv`: **9 con coordenadas, 6 sin ellas**; todos los nombres del agregado existen en el CSV y viceversa |
| Pruebas | **40 aprobadas** en el entorno bloqueado (42,1 s) y en el primer entorno de prueba (16,6 s); ver §7 |
| Aplicación | `AppTest` ejecutó `app.py` y las 5 vistas sin excepciones, en ambos entornos |

No verificado (se toma de la documentación del Integrante 1):

- Métricas de `eval/ml/resultados.json`, registro MLflow, tiempos y cobertura de código (100 / 96 / 93 / 83 %). No se reentrenó ni se corrió `pytest --cov`.
- `dvc status` / `dvc repro` (podrían escribir en `.dvc/tmp`).
- Lint con `ruff`: ya ejecutado en el entorno bloqueado. Encontró **9 observaciones, todas en código del Integrante 1** (3 en `src/data/` y 6 en `notebooks/`: orden de imports, un `dict()` evitable, un `zip()` que admite `pairwise()` y un `int()` redundante). No se corrigieron: son archivos ajenos. El código nuevo del Integrante 2 deberá pasar `ruff check` limpio.
- La documentación del propio Integrante 1 declara resultados modestos: RF mejora el MAE en 4,73 % con IC 95 % que incluye el cero, y la cobertura de los intervalos queda en 69,4 % y 77,8 % frente a 80 % y 90 % nominal. Hay que respetarlo al citar el módulo ML.

## 7. Estado funcional del proyecto

| Componente | Estado | Detalle |
|---|---|---|
| Ingesta y validación pandera | **Verificado** | Pruebas en verde |
| Agregados y monitoreo | **Verificado** | Pruebas en verde |
| Capa geo (`loaders.py`) | **Verificado** | Prueba de CRS, rango en Perú y procedencia |
| Pronóstico (contrato Pydantic) | **Verificado** (contrato) / **parcial** (calidad del modelo) | Ver §6 |
| App Streamlit | **Verificado** | Arranca y las 5 vistas se renderizan |
| Mapa v1 | **Parcial** | Se renderiza, pero **sin pruebas**, sin base cartográfica (ejes lon/lat con el contorno de Piura), sin animación, sin comparación, sin capas |
| Grafo LangGraph del Escenario 2 | **Parcial** | La vista se renderiza y existe `eval/escenario_2.json`, pero **ninguna prueba de `tests/` invoca el grafo** |
| Visión (todo el módulo) | **Pendiente** | No existe código, datos, documentos ni contrato |
| RAG, LLM, agente completo, CI, Docker, Makefile | **Pendiente** | Fuera de mi alcance |

**Entorno de prueba (primera pasada).** Al inicio no existía `.venv`. Para no instalar nada, copié el árbol de trabajo (sin `.git`) a la carpeta temporal y ejecuté ahí con el Python global (3.13.5). Sus versiones diferían de las bloqueadas:

| Paquete | Global | `uv.lock` |
|---|---|---|
| pandas | 2.3.3 | 3.1.1 |
| plotly | 6.4.0 | 7.2.0 |
| streamlit | 1.50.0 | 1.67.0 |
| numpy | 2.1.3 | 2.5.5 |
| pytest | 9.0.2 | 9.2.0 |

Por eso ese primer resultado era **indicativo, no definitivo**.

**Verificación en el entorno bloqueado (con tu autorización, decisión 5).** Se ejecutó `uv sync --locked` en la raíz del repositorio: crea `.venv` (ignorado por Git) y **no modifica `pyproject.toml` ni `uv.lock`**. Resultado: pandas 3.1.1, plotly 7.2.0, streamlit 1.67.0 y numpy 2.5.5, tal como fija el lock; **40 pruebas aprobadas en 42,1 s**; `AppTest` ejecutó las 5 vistas sin excepciones; `git status` siguió limpio. Las 10 advertencias de scikit-learn sobre `bandera_veda` están documentadas por el Integrante 1.

## 8. Dependencias instaladas y faltantes

**Declaradas en `pyproject.toml`:** 23 de ejecución (incl. `streamlit`, `plotly`, `geopandas`, `pyproj`, `shapely`, `pandera`, `pydantic`, `langgraph`, `scikit-learn`, `shap`, `streamlit-aggrid`) y 5 de desarrollo (`pytest`, `pytest-cov`, `ruff`, `jupyter`, `ipykernel`). Python `>=3.12`.

**Presentes en `uv.lock` de forma transitiva, sin declarar:** `pillow 13.0.0`, `pydeck 0.9.3`, `scipy 1.18.1`, `langchain-core 1.8.5` (necesario para `@tool`), `tqdm`.

**Ausentes de `uv.lock`** (necesarias según el Plan §1):

| Paquete | Para qué | Bloque |
|---|---|---|
| `imagehash` | Deduplicación pHash | B |
| `torch`, `torchvision`, `timm` | Transfer learning ResNet18 / EfficientNet-B0 | B |
| `albumentations` | Aumentos de datos | B |
| `pytorch-grad-cam` (o implementación propia) | Grad-CAM | B |
| `onnxruntime` / `onnx` | Exportación y velocidad | B (Etapa 2) |
| `kaleido` | Descarga de imagen del mapa y mapa estático | A |
| `opencv`, `scikit-image` | Solo si hacen falta (p. ej. desenfoque); no se asume | B |
| `folium` / `streamlit-folium` | **No recomendado**: depende de tiles externos | A |

Declarar de forma directa lo que ya es transitivo (`pillow`, `pydeck`) es preferible a depender del azar. **Cada instalación se justificará y se te pedirá aprobación antes.**

Recursos locales: 172 GB libres, GPU NVIDIA RTX 4050 Laptop, rutas largas habilitadas en Windows (`LongPathsEnabled=1`). La rueda de `torch` en PyPI para Windows es de CPU; usar CUDA exigiría un índice específico (decisión posterior).

## 9. Módulos reutilizables para el Integrante 2

| Módulo | Qué aporta | Cómo reutilizarlo |
|---|---|---|
| `src/geo/loaders.py` | `cargar_puertos()` (GeoDataFrame con procedencia y descarta puertos sin coordenadas), `cargar_limites()`, `puertos_fuera_de_peru()`, `CRS_*`, `LIMITE_PIURA` | Base del mapa v2, sin duplicar |
| `data/geo/puertos.csv` y `piura.geojson` | 9 puertos con fuente por punto; límite departamental IGN (licencia ODC-BY) | Capas locales, funcionan sin internet |
| `src/data/monitoreo.py` | `AGREGADOS`, `Filtros` (Pydantic), `filtrar()`, `generar_reporte_monitoreo()` | Filtros del mapa y comparación entre puertos |
| `data/aggregates/desembarques_mensuales.parquet` | Esquema exacto `puerto, especie, fecha, toneladas` | Fuente única del mapa |
| `src/ui/charts.py` | Patrón de funciones puras que devuelven figuras Plotly | Copiar el patrón en `src/ui/maps.py` |
| `src/ui/dashboard_ml.py` | `panel_filtros()`, `_grafico()` (fuente y corte en cada gráfico), caché por fecha de modificación | Mantener la misma convención |
| `src/ml/pronostico.py` | Patrón de contrato: Pydantic, `Literal` de estados de negocio, `advertencias`, sin excepciones por casos de negocio | Modelo para `identificar_especie()` |
| `src/core/escenario_ml.py` | Patrón de LangGraph: estado tipado, arista condicional, traza | Referencia para la herramienta de visión |
| `src/ml/features.ESPECIES_OBJETIVO` | Las 3 especies piloto | Fuente de verdad del catálogo |
| `tests/test_monitoreo_dashboard.py` | Ejemplo de `AppTest` | Pruebas de UI del mapa y de visión |

## 10. Problemas y riesgos encontrados

**Ramas y flujo**

1. La premisa "`main` y `etapa1` difieren" no se cumple en el remoto. Confirmar con el Integrante 1 que no tiene trabajo sin publicar.
2. Eres `celeste1005` y el propietario es `BrianGonzV`. La integrante declara tener permiso de escritura (decisión 4); **no se verificó técnicamente**, porque hacerlo implicaría un push. Si al publicar falla, el camino es fork + Pull Request.
3. La carpeta de trabajo está dentro de un paquete de sandbox (`AppData\Local\Packages\sandbox.{…}\AC\`). No encontré otro clon de biomar en `Documents\GitHub`. La integrante confirmó que **GitHub Desktop apunta a esta misma carpeta** (decisión 4).
4. Puntos calientes de conflicto si el Integrante 1 o 4 siguen publicando: `app.py`, `src/ui/dashboard_ml.py`, `pyproject.toml`, **`uv.lock`**, `docs/ux/catalogo_visualizaciones.md`, `docs/metricas_aceptacion.md`.

**Mapas**

5. **Cobertura del mapa: 29,5 %.** Sin coordenadas: PDP PRIVADO 1–5 y TPZ PARACHIQUE = 459 887 TMB (70,5 %). Los tres mayores desembarques son privados anónimos (PDP 3, 4 y 2). Por especie, sin coordenadas: POTA 79,8 %, CONCHA DE ABANICO 15,8 %, MERLUZA 3,0 %. **No se deben imputar coordenadas.** El mapa debe mostrar siempre un aviso de cobertura y la tabla de puntos sin ubicación.
6. CONCHA DE ABANICO solo tiene datos en 2 puertos (DPA PARACHIQUE y PDP PRIVADO 4): con ese filtro el mapa muestra un único punto.
7. Las coordenadas son **referenciales** (cuadro INEI/DHN y ANA), no ubicaciones exactas de muelles.
8. **La coropleta regional no está respaldada por los datos**: todo el conjunto es del departamento de Piura. Una coropleta por provincia o distrito exigiría polígonos oficiales con licencia verificada (datos nuevos en `data/geo/`). Requiere tu decisión.
9. `pydeck` por defecto usa tiles externos; el modo offline debe fijar `map_style=None` y capas GeoJSON locales.
10. El mapa v1 no tiene pruebas.

**Visión**

11. **No hay imágenes.** No existe `data/raw/images/`, ni `metadata.csv`, ni `configs/clases.yaml`, ni los documentos de la Etapa 1 (`inventario_imagenes.md`, `protocolo_captura.md`, `datasheet_imagenes.md`). La captura de fotos es una tarea física; **no puedo suplirla**.
12. `.gitignore` y `data/raw/.gitignore` no excluyen imágenes. Riesgo de subir fotos (con consentimiento y EXIF) a Git por accidente. Hay `lfs.repositoryformatversion` en la configuración local, pero ningún patrón LFS en `.gitattributes`. Falta decidir el almacenamiento: DVC (sin remoto configurado) u otro.
13. El catálogo POTA / CONCHA DE ABANICO / MERLUZA es el del piloto de Integrante 1, pero el Plan exige cerrarlo con un especialista (E1-P2-03). Lo trataré como **propuesta pendiente de validación**.
14. Riesgo de *shortcut learning* (fondo, caja, luz o mercado asociados a una especie) y de fuga por ejemplar o sesión: se mitiga con splits agrupados y Grad-CAM, pero solo puede medirse con imágenes reales.
15. El Plan fija ≥150 fotos (Etapa 1) y ≥350 (Etapa 2); si no se alcanzan, se declara y se acota (Plan B del Plan §7).

**Dependencias y reproducibilidad**

16. **`uv.lock` es dependencia de la etapa DVC `evaluacion_ml`** (`dvc.yaml`, etapa congelada). Al añadir librerías de visión, la huella de `uv.lock` en `dvc.lock` dejará de coincidir. Hay que coordinarlo con el Integrante 1 y comprobar `dvc status` después.
17. `torch` y compañía aumentarán mucho el tamaño del entorno y del lock (hoy 1,1 MB).
18. ~~Entorno de verificación no equivalente al bloqueado~~. **Resuelto:** las pruebas y la app se repitieron en el entorno de `uv sync --locked` (ver §7).
19. No hay CI, por lo que nada garantiza que las pruebas pasen en un clon limpio.

**Integración**

20. **No existe contrato para `identificar_especie`** en el repositorio. El Plan asigna al Integrante 4 firmar los contratos; hay que pedirlo o proponerlo antes de integrar.
21. `docs/entrega_integrante1.md` y `docs/auditoria_cifras_ml.md` dejan **tres compromisos pendientes para mí**: revisar el mapa en la app final, compartir el JSON de evaluación de visión (`eval/vision/resultados.json`, que no puede existir sin imágenes) y firmar el cotejo de cifras.
22. El shell actual es un selector lateral y no `st.navigation`/`pages/`; las vistas nuevas dependen de la decisión del Integrante 4 sobre el shell.

## 11. Tareas pendientes del Integrante 2

Etapa 1 (Plan §4): **ninguna de las 12 tareas figura en el repositorio.**

| ID | Tarea | ¿Puede avanzar sin fotos? |
|---|---|---|
| E1-P2-01 | Inventario de fuentes de imágenes con licencia | Sí (investigación real, sin inventar licencias) |
| E1-P2-02 | Protocolo de captura y consentimiento | Sí |
| E1-P2-03 | Reunión con especialista y `configs/clases.yaml` | Parcial: borrador sí; cierre requiere al especialista |
| E1-P2-04 | Campaña de captura 1 (≥150 fotos) | **No** (trabajo de campo) |
| E1-P2-05 | Herramienta de anotación y guía | Guía sí; Label Studio/CVAT requiere instalar |
| E1-P2-06 | Anotación y Cohen's κ | **No** |
| E1-P2-07 | Deduplicación (pHash + embeddings) | Código y pruebas sí; ejecución real **no** |
| E1-P2-08 | Splits sin fuga + `tests/test_no_leakage_vision.py` | Código y prueba con **fixtures sintéticos** sí; splits reales **no** |
| E1-P2-09 | ≥2 antecedentes de visión verificados | Sí (DOI/URL verificados) |
| E1-P2-10 | Datasheet de imágenes v0 | Estructura sí; cifras **no** |
| E1-P2-11 | Costo de error y métricas de aceptación (visión) | Sí (texto y criterios, sin metas numéricas inventadas) |
| E1-P2-12 | Catálogo de visualizaciones (visión y mapa) | Sí |

Etapas 2 a 4 (resumen): campaña 2 (≥350 fotos), auditoría de etiquetas, referencias de comparación, transfer learning, evaluación en test, calibración y umbral τ, Grad-CAM y galería de errores, ONNX, model card, `identificar_especie`, mapa v0 y final, Dashboard C y Laboratorio CV, robustez, pruebas `AppTest`, reporte visual y escenarios de feria. **Todo lo que mide un modelo depende de las fotos.**

## 12. Estrategia recomendada para crear `Celeste2`

Como `main` = `origin/main` = `origin/data/etapa1` = `406f819`, **no hace falta fusionar nada**.

1. Precondición (ya verificada): árbol limpio y sin stash.
2. Crear la rama local desde `main`, sin tocarlo:
   ```powershell
   git switch -c Celeste2 main
   ```
   En GitHub Desktop: *Current Branch → New Branch → `Celeste2` → basada en `main`*.
3. Verificar que `Celeste2` y `main` comparten SHA (`git rev-parse Celeste2 main`).
4. **No publicar** hasta que lo autorices. Al publicar: `git push -u origin Celeste2` (requiere permiso de escritura) o fork + Pull Request.
5. Sincronización: antes de cada bloque, `git fetch` (no cambia el árbol) para detectar commits nuevos de Brian. Integrar con `git merge origin/main` solo con tu autorización, nunca con `rebase` ni `--force`. Si `uv.lock` entra en conflicto, se regenera con `uv lock`, no se mezcla a mano.
6. Siguiendo el Plan §3.4: Pull Request hacia `main` revisado por otro integrante; nada se escribe en `main` directamente.
7. Si aparece una rama `etapa1` con contenido distinto en otro equipo, se revisa **antes** de crear `Celeste2` y se decide entre ambas.

## 13. Plan de implementación por bloques

| Bloque | Objetivo | Crea | Modifica | Dependencias | Depende de fotos |
|---|---|---|---|---|---|
| **0 Preparación** | Rama y contratos | `Celeste2`, este informe | — | — | No |
| **A1 Mapa v2 base** | Puertos (tamaño ∝ TMB) desde el agregado, tabla de los 6 sin coordenadas y aviso de cobertura | `src/ui/maps.py`, `tests/test_mapa.py` | Nada al inicio: vista nueva junto a la v1 | Ninguna | No |
| **A2 Tiempo y comparación** | Deslizador/animación mensual, comparación de 2 puertos, detalle con serie | `src/ui/maps.py` | — | Ninguna | No |
| **A3 Offline y exportación** | Capas GeoJSON locales, columnas 3D `pydeck` sin tiles, descarga de imagen, prueba sin internet | — | `pyproject.toml`, `uv.lock` | `pydeck` (declarar), `kaleido` (nueva) | No |
| **A4 Coropleta** | Solo si hay polígonos oficiales con licencia | — | `data/geo/` | Decisión tuya | No |
| **B1 Catálogo y protocolo** | Clases, criterio «no identificable», protocolo, esquema de metadatos | `configs/clases.yaml` (borrador), `docs/protocolo_captura.md`, `docs/inventario_imagenes.md`, `src/vision/metadatos.py`, pruebas | — | Ninguna (pandera ya está) | No |
| **B2 Dataset** | Deduplicación pHash y splits agrupados por ejemplar y sesión + prueba de no fuga | `src/vision/dedup.py`, `src/vision/splits.py`, `tests/test_no_leakage_vision.py` | — | `imagehash`, `pillow` | Código no; resultados sí |
| **B3 `identificar_especie`** | Contrato Pydantic, validación de archivo (MIME real, tamaño, corrupta), rechazo, `modelo_no_cargado` | `src/vision/identificar.py`, `tests/test_vision_robustez.py` | — | `pillow` | No |
| **B4 Calibración** | Temperature scaling, ECE, curva cobertura-riesgo, umbral τ (solo funciones) | `src/vision/calibracion.py`, pruebas numéricas con logits sintéticos | — | `scipy` (ya en lock) | Código no; valores sí |
| **B5 Grad-CAM** | Envoltura y prueba de formas con una red mínima de pesos aleatorios | `src/vision/gradcam.py` | — | `torch` (+ `torchvision`, `timm`) | Código no; interpretación sí |
| **B6 Entrenamiento y evaluación** | Referencias, transfer learning, métricas, ONNX, model card | `src/vision/*`, `eval/vision/` | — | `albumentations`, `onnxruntime` | **Bloqueado hasta tener fotos** |
| **C1 LangGraph** | Herramienta `@tool` que envuelve `identificar_especie` | `src/vision/herramienta.py` | **No** toca `escenario_ml.py` | `langchain-core` (en lock) | No |
| **C2 Vistas** | «Identificación visual» y «Laboratorio CV», con estados vacíos y sin modelo | `src/ui/vision_views.py`, pruebas `AppTest` | `app.py` (2–3 líneas, coordinar con Integrante 4) | Ninguna | No |
| **C3 Documentación** | Model card y datasheet (esqueleto sin cifras), entradas de catálogo y métricas | `docs/model_card_vision.md`, `docs/datasheet_imagenes.md` | `docs/ux/catalogo_visualizaciones.md`, `docs/metricas_aceptacion.md` (compartidos) | Ninguna | No |

Reglas de honestidad: no se publicarán métricas, curvas, matrices ni modelos entrenados mientras no existan fotos reales. Las pruebas con datos sintéticos validan **cálculos y contratos**, y se rotularán así.

## 14. Propuesta de primeros commits

Mensajes en estilo Conventional Commits (Plan §3.4). Cada uno es pequeño y revisable en GitHub Desktop.

| # | Mensaje | Contenido |
|---|---|---|
| 1 | `docs: auditoría del repositorio para el integrante 2` | `docs/auditoria_integrante2.md` |
| 2 | `docs(vision): protocolo de captura e inventario de fuentes de imágenes` | B1, solo documentos |
| 3 | `feat(vision): catálogo de clases y esquema de metadatos del dataset` | `configs/clases.yaml` (borrador), `src/vision/metadatos.py`, pruebas |
| 4 | `feat(mapa): puertos georreferenciados con aviso de cobertura` | A1 |
| 5 | `feat(mapa): animación mensual y comparación de dos puertos` | A2 |
| 6 | `feat(vision): identificar_especie con validación de archivo y rechazo` | B3 + `test_vision_robustez.py` |
| 7 | `build(deps): agregar imagehash, pillow y pydeck` | Separado de la lógica, con justificación |
| 8 | `feat(vision): deduplicación y splits sin fuga` | B2 + prueba de no fuga |

## Decisiones que necesito de ti antes de continuar

1. ¿Confirmas que `etapa1` equivale a `data/etapa1` (idéntica a `main`) y que Brian no tiene una rama sin publicar?
2. ¿Autorizas crear `Celeste2` en local desde `main` (sin push)?
3. ¿Autorizas guardar este informe como `docs/auditoria_integrante2.md` en `Celeste2` (primer commit)?
4. ¿Esta carpeta es la que usa GitHub Desktop, y tienes permiso de escritura en el repositorio de BrianGonzV?
5. ¿Autorizas `uv sync --locked` para validar con el entorno bloqueado (crea `.venv`, ignorado por Git)?
6. Mapa: ¿dejo la v1 y añado la v2 como vista nueva (recomendado), o la reemplazo?
7. Coropleta: ¿se omite, o se busca un polígono provincial/distrital oficial?
>>>>>>> 7f8a476 (docs: auditoría del repositorio para el integrante 2)
## Registro de decisiones

| # | Decisión | Estado | Resultado |
|---|---|---|---|
| 1 | `etapa1` equivale a `data/etapa1` (idéntica a `main`) y Brian no tiene una rama sin publicar | **Abierta** | Falta que se confirme con el Integrante 1 |
| 2 | Crear `Celeste2` en local desde `main`, sin push | **Resuelta** | Creada en `406f819`; sin publicar |
| 3 | Guardar este informe como `docs/auditoria_integrante2.md` en `Celeste2` | **Resuelta** | Commit `7f8a476` |
| 4 | Esta carpeta es la de GitHub Desktop y hay permiso de escritura en BrianGonzV/biomar-intelligence | **Resuelta por declaración** | Afirmado por la integrante; **no verificado técnicamente**. Se comprobará al publicar `Celeste2`, que requiere autorización expresa |
| 5 | `uv sync --locked` | **Resuelta** | Ejecutado; ver §7 |
| 6 | Mapa v1 y v2 | **Resuelta** | La v2 se añade **junto a la v1** como vista nueva (`src/ui/maps.py`); no se edita `mapa()` de `dashboard_ml.py`. Reemplazar la v1 se decidirá después, con acuerdo del Integrante 1 |
| 7 | Coropleta regional | **Resuelta** | **Se omite por ahora** y se documenta como limitación: un solo departamento no permite comparar regiones. Se retoma solo con polígonos oficiales de licencia verificada |

Consecuencia sobre el plan: el bloque **A4 (coropleta)** queda fuera del alcance inmediato, y **A1** se implementa sin tocar `src/ui/dashboard_ml.py`; solo requerirá registrar la vista nueva en `app.py` (archivo compartido, a coordinar con el Integrante 4).

Herramienta añadida al equipo local: GitHub CLI 2.106.0 (`gh`), instalada con `winget` para tu usuario. **Aún no ha iniciado sesión**; hará falta `gh auth login` por tu parte antes de usarla.
