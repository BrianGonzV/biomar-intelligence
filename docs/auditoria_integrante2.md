<<<<<<< HEAD
# Auditoría inicial y plan de ejecución — Integrante 2

> **Snapshot histórico:** esta auditoría precede la incorporación local de las
> 376 fotografías y no representa el estado actual del dataset. Consultar
> [datasheet de imágenes](datasheet_imagenes.md),
> [inventario](inventario_imagenes.md) y
> [estado del Gate 3](pruebas/gate_3_estado.md) para el estado vigente.

**Alcance:** visión artificial y mapas de BioMar Intelligence, auditado contra el prompt maestro del Integrante 2 y el estado actual del repositorio. Esta auditoría distingue presencia de archivos de funcionalidad ejecutable y no supone fotografías, etiquetas, permisos, verificaciones o resultados no disponibles.
>>>>>>> c0ace0b (etapa 4)

| | |
|---|---|
| Proyecto | BioMar Intelligence (Grupo 09), Plan Maestro v3 |
| Repositorio | `https://github.com/BrianGonzV/biomar-intelligence` |
| Fecha de la auditoría | 2026-11-29 |
| Rama y commit auditados | `main` @ `406f819` |
| Modo | Solo lectura. No se modificó ningún archivo del repositorio, no se instalaron dependencias, no se crearon ramas, no se hizo merge ni push. |
| Estado | Guardado en la rama `Celeste2` con autorización expresa. Las siete decisiones del final siguen abiertas, salvo la creación de la rama y el guardado del informe. |

## Hallazgos clave

1. **No existe una rama `etapa1` distinta de `main`.** El remoto solo tiene `main` y `data/etapa1`, y ambas apuntan al mismo commit `406f819`. No hay nada que fusionar: `Celeste2` se crea directamente desde `main`.
2. **El repositorio contiene solo el trabajo del Integrante 1.** No hay nada de visión, RAG, LLM, agentes, CI, Docker ni `pages/`. No existe ninguna imagen del dataset ni ningún entregable de la Etapa 1 del Integrante 2.
3. **El mapa actual (v1) funciona, pero solo cubre el 29,5 % del volumen.** Los 6 puertos sin coordenadas concentran 459 887 de 652 620 TMB (70,5 %). Para POTA, el 79,8 % queda fuera del mapa.
4. **Las 40 pruebas existentes pasan y la app arranca**, pero se verificó en un entorno que **no es el del `uv.lock`** (no existe `.venv`, y no se instaló nada).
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
| Pruebas | **40 aprobadas** en 16,6 s (ver §7 sobre el entorno) |
| Aplicación | `AppTest` ejecutó `app.py` y las 5 vistas sin excepciones |

No verificado (se toma de la documentación del Integrante 1):

- Métricas de `eval/ml/resultados.json`, registro MLflow, tiempos y cobertura de código (100 / 96 / 93 / 83 %). No se reentrenó ni se corrió `pytest --cov`.
- `dvc status` / `dvc repro` (podrían escribir en `.dvc/tmp`).
- Lint con `ruff` (no está instalado).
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

**Entorno de prueba.** No existe `.venv`. Para no instalar nada, copié el árbol de trabajo (sin `.git`) a la carpeta temporal y ejecuté ahí con el Python global (3.13.5). Sus versiones difieren de las bloqueadas:

| Paquete | Global | `uv.lock` |
|---|---|---|
| pandas | 2.3.3 | 3.1.1 |
| plotly | 6.4.0 | 7.2.0 |
| streamlit | 1.50.0 | 1.67.0 |
| numpy | 2.1.3 | 2.5.5 |
| pytest | 9.0.2 | 9.2.0 |

Por eso el resultado es **indicativo, no definitivo**. Una validación fiel requiere `uv sync --locked`, que crea `.venv` (ignorado por Git) y necesita tu autorización. Las 10 advertencias de scikit-learn sobre `bandera_veda` están documentadas por el Integrante 1.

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
2. Eres `celeste1005` y el propietario es `BrianGonzV`. **No he comprobado si tienes permiso de escritura**; hacerlo implicaría un push. Si no lo tienes, el camino es fork + Pull Request.
3. La carpeta de trabajo está dentro de un paquete de sandbox (`AppData\Local\Packages\sandbox.{…}\AC\`). No encontré otro clon de biomar en `Documents\GitHub`. Hay que confirmar que **GitHub Desktop apunta a esta misma carpeta**.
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
18. Entorno de verificación no equivalente al bloqueado (ver §7).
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
