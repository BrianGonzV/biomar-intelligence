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

