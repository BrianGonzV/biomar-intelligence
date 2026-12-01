# Informe final de desarrollo — Integrante 2

**Proyecto:** BioMar Intelligence · Grupo 09  
**Rama de trabajo:** `feature/vision-integrante-2`  
**Fecha:** 30 de noviembre de 2026  
**Alcance:** funcionalidades de visión artificial y ampliaciones cartográficas solicitadas en el Prompt Maestro. El Plan Maestro se utilizó como contexto, no como instrucción para ampliar este alcance.

> **Snapshot histórico:** el estado de datos descrito aquí es anterior a la
> incorporación local de las fotografías. El estado actual y sus bloqueos se
> mantienen en [datasheet_imagenes.md](datasheet_imagenes.md),
> [inventario_imagenes.md](inventario_imagenes.md) y
> [gate_3_estado.md](pruebas/gate_3_estado.md).

## Resumen de entrega

Se incorporó un paquete modular de visión artificial, flujos de preparación/anotación, contratos defensivos de inferencia, entrenamiento y evaluación reproducibles, paneles Streamlit, ampliaciones del mapa existente y documentación de metodología y límites. Los módulos están preparados para operar cuando exista un corpus autorizado.

El dataset visual actual está vacío: `data/raw/images/metadata.csv` contiene solo la cabecera; el resumen de auditoría reporta 0 registros, 0 imágenes válidas y 0 imágenes autorizadas para modelado. No hay pesos de modelo ni métricas visuales. Por tanto, la entrega es una implementación técnica y documental parcial del objetivo integral; no equivale a un modelo validado ni a una campaña de captura/anotación terminada.

## Funcionalidades incorporadas

### 1. Gobierno, captura y anotación

- Catálogo piloto de especies con enlaces taxonómicos y advertencia de aprobación experta pendiente: `configs/vision_clases.yaml`.
- Plantilla de metadatos y reglas de elegibilidad de modelado: `data/raw/images/metadata.csv`, `src/vision/schemas.py`.
- Instrucciones de exclusión de fotos del control de versiones y descripción del inventario: `data/raw/images/.gitignore`, `data/raw/images/README.md`.
- Inventario de fuentes, licencia y condiciones de reutilización: `docs/inventario_imagenes.md`.
- Protocolo de captura, consentimiento en blanco y guía de anotación: `docs/protocolo_captura.md`, `docs/consentimiento_captura.md`, `docs/guia_anotacion_vision.md`.
- Configuración de etiquetas Label Studio y utilidades de exportación/importación de tareas/anotaciones: `configs/label_studio_vision.xml`, `src/vision/annotations.py`.
- Datasheet, auditoría de etiquetas y matriz bibliográfica: `docs/datasheet_imagenes.md`, `docs/auditoria_etiquetas.md`, `docs/matriz_antecedentes_vision.md`, `docs/antecedentes_vision.bib`.
- Los formularios son plantillas; no contienen firmas, permisos concedidos, anotaciones o aprobación taxonómica.

### 2. Dataset, integridad y particiones

- Lectura estricta de metadatos con Pydantic y rechazo de rutas absolutas o con escape del directorio del proyecto.
- Verificación de extensiones, tamaño, dimensiones, decodificación y corrupción de imagen.
- Hash SHA-256 y hash perceptual; búsqueda de duplicados exactos/similares marcada para revisión humana y sin borrar archivos.
- Unión de imágenes que comparten ejemplar o sesión y creación de particiones train/validation/test con grupos disjuntos.
- Comprobación de fuga entre grupos, ejemplares y sesiones; cálculo de Cohen's Kappa si se aportan pares de anotaciones.
- CLI `src.vision.prepare` que genera auditoría CSV, candidatos duplicados CSV y resumen JSON. Solo intenta producir split si hay registros elegibles.
- Evidencia actual generada en `eval/vision/`: dataset vacío y cero candidatos de duplicado. El split de visión no se generó.

### 3. Modelos y evaluación

- Transformaciones de entrenamiento/evaluación con Albumentations: `src/vision/augmentations.py`.
- Baseline de clase mayoritaria; embeddings congelados ResNet18 + regresión logística; baseline CLIP zero-shot opcional: `src/vision/baselines.py`.
- Entrenamiento transfer learning ResNet18/EfficientNet-B0 en dos fases, early stopping, semillas, ajuste parcial de capas, hashes del contenido de entrenamiento y checkpoint con metadatos: `src/vision/training.py`.
- Búsqueda Optuna para resolución, intensidad de aumento y tasas de aprendizaje. La selección se limita a macro-F1 de validación y no usa el test: `src/vision/tuning.py`.
- Evaluador de test independiente con matriz de confusión, clasificación por clase, recall, ECE, bins de fiabilidad, cobertura-riesgo, bootstrap agrupado y cortes por ángulo/iluminación: `src/vision/evaluation.py`, `src/vision/calibration.py`.
- Selección opcional de umbral de rechazo a partir de un máximo de riesgo y cobertura mínima explícitos; no se fija un umbral universal.
- Grad-CAM para backbones implementados, exportación ONNX y medición de latencia por CPU/CUDA cuando el runtime detecta el proveedor: `src/vision/gradcam.py`, `src/vision/export.py`.
- No se instalaron los extras de visión, no se descargaron pesos externos y ninguno de los modelos/baselines se entrenó o midió en datos reales.

### 4. Contrato e interfaz

- Inferencia `identificar_especie` con validaciones de contenido, MIME, extensión, peso y cantidad de píxeles; hash de imagen y estados explícitos de no evaluable, checkpoint ausente, rechazo y error técnico.
- No descarga pesos automáticamente; sin checkpoint responde `modelo_no_cargado`.
- Panel **Visión** integrado a la navegación actual: carga de imagen, advertencias, top-k, confianza calibrada disponible, Grad-CAM con opacidad y descarga JSON.
- Panel **Laboratorio CV** lee resultados persistidos del test y presenta métricas, matriz de confusión, clasificación por clase, fiabilidad, cobertura-riesgo y recall. En ausencia de informe explica que no hay resultados.
- Model card, galería de errores y plantilla del escenario de demostración: `docs/model_card_vision.md`, `docs/galeria_errores_vision.md`, `docs/pruebas/escenario_1.md`.
- Los resultados de interfaz dependen de un artefacto entrenado; el estado actual muestra ausencia de modelo y no produce una clasificación.

### 5. Cartografía

- El mapa preexistente fue ampliado con selector de vistas: marcadores, animación mensual, columnas 3D, coropleta de Piura y comparación temporal de dos puertos.
- Se incorporó descarga HTML autocontenida y PNG renderizado localmente, sin tiles requeridos.
- Se muestran fuentes de coordenadas y se avisa cuando hay puntos observados sin coordenadas verificadas.
- La coropleta representa solo el polígono departamental disponible. No se atribuye geometría por puerto ni se presenta granularidad espacial inexistente.
- No se implementaron sparklines emergentes por puerto. Aunque las vistas no configuran un mapa base remoto, no se hizo prueba de red aislada.

## Archivos creados

- `configs/label_studio_vision.xml`, `configs/vision_clases.yaml`.
- `data/raw/images/README.md`, `data/raw/images/.gitignore`, `data/raw/images/metadata.csv` (plantilla vacía).
- `src/vision/__init__.py`, `annotations.py`, `augmentations.py`, `baselines.py`, `calibration.py`, `dataset.py`, `evaluation.py`, `export.py`, `gradcam.py`, `inference.py`, `prepare.py`, `schemas.py`, `training.py`, `tuning.py`.
- `src/geo/maps.py`, `src/ui/dashboard_vision.py`.
- `tests/test_no_leakage_vision.py`, `tests/test_vision.py`, `tests/test_vision_robustez.py`.
- Documentación nueva: `docs/auditoria_integrante2.md`, `docs/auditoria_etiquetas.md`, `docs/antecedentes_vision.bib`, `docs/consentimiento_captura.md`, `docs/datasheet_imagenes.md`, `docs/galeria_errores_vision.md`, `docs/guia_anotacion_vision.md`, `docs/informe_final_integrante2.md`, `docs/inventario_imagenes.md`, `docs/manual_usuario.md`, `docs/matriz_antecedentes_vision.md`, `docs/model_card_vision.md`, `docs/protocolo_captura.md`, `docs/pruebas/escenario_1.md`.
- Artefactos iniciales de auditoría sin ejemplos reales: `eval/agente_tareas_cv.csv`, `eval/vision/auditoria_imagenes.csv`, `eval/vision/candidatos_duplicados.csv`, `eval/vision/resumen_dataset.json`.

## Archivos existentes modificados

- `app.py`: navegación para los paneles de visión y laboratorio CV.
- `src/ui/dashboard_ml.py`: selector y descargas del mapa, vistas temporales/3D/regionales y comparación.
- `pyproject.toml`, `uv.lock`: Pillow como dependencia directa y extra opcional `vision` (Albumentations, ONNX, ONNX Runtime, OpenCLIP, Torch y Torchvision).
- `.gitignore`: archivos temporales y entorno local de pruebas.
- `docs/metricas_aceptacion.md`: métricas y costo de error de CV.
- `docs/ux/catalogo_visualizaciones.md`: catálogo actualizado con vistas nuevas y limitaciones.
- `docs/manual_tecnico.md`, `docs/guia_anotacion_vision.md`: comandos y operación local documentados.
- `FUNCIONALIDADES_DESARROLLADAS.md`: inventario funcional previo extendido con la implementación del Integrante 2.

## Archivos preexistentes conservados

Se mantuvieron los datos, artefactos y resultados existentes del Integrante 1, la aplicación tabular, el pronóstico, el grafo de escenario, los datos DVC, el split ML temporal y las pruebas previas. No se borraron imágenes, modelos, resultados ni archivos del usuario; no se modificaron datos de entrenamiento tabulares ni sus resultados congelados.

## Verificación ejecutada

- `uv run python -m src.vision.prepare`: completado; resumen reportó 0 metadatos, 0 archivos válidos, 0 autorizados y dataset vacío.
- Suite automatizada del repositorio: **54 pasaron, 1 omitida**, en la última corrida antes de los cambios finales de seguridad/calibración. Debe consultarse la corrida final tras estos cambios en esta sesión.
- Ruff: los módulos de visión inicialmente fueron corregidos y la corrida anterior pasó; se debe confirmar en la verificación final tras los cambios recientes.
- `uv.lock`: lock actualizado después de agregar la dependencia opcional de OpenCLIP; la comprobación final se registra al terminar.
- No se verificaron entrenamiento, evaluación CV real, pruebas de UI con Streamlit AppTest, prueba de red desconectada, ejecución del runtime ONNX, sesión Label Studio, usuarios, feria o vídeo.

## Pendientes externos

Para cerrar el objetivo completo faltan: corpus de fotografías con derechos/consentimiento y metadatos; decisión de taxonomía por especialista; doble anotación y adjudicación; suficientes grupos independientes por clase para train/validation/test; ejecución del extra `vision` en hardware elegido; entrenamiento, calibración y test real; revisión de explicaciones y casos fuera de catálogo; ejecución de escenarios con personas, prueba presencial, vídeo y evidencia final. Hasta entonces no deben citarse métricas, afirmar identificación taxonómica validada ni usar el prototipo en decisiones pesqueras.

## Comandos disponibles

```powershell
uv sync --locked --extra vision
uv run python -m src.vision.prepare
uv run python -m src.vision.tuning --architecture resnet18 --trials 12
uv run python -m src.vision.evaluation
uv run streamlit run app.py --server.address 127.0.0.1
```

La búsqueda, entrenamiento y evaluación requieren imágenes autorizadas, metadatos completos, split grupal y pesos/recursos compatibles. Los comandos no sustituyen esas entradas.
