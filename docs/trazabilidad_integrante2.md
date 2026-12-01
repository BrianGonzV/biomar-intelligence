# Trazabilidad del Integrante 2

Fuente: Plan Maestro v3, tablas de las etapas 1 a 4 (págs. 14, 19, 24 y 29), y auditoría local. Estado revisado en `Celeste2`. Los puntos son los asignados por el plan, no puntos obtenidos. Ninguna fila pendiente se considera cumplida por preparar infraestructura. Las rutas futuras son propuestas; los archivos existentes están marcados como tales.

> **Snapshot histórico:** los estados de imágenes y mapas reflejan una línea base
> anterior a las correcciones actuales. Consultar
> [datasheet de imágenes](datasheet_imagenes.md),
> [inventario de imágenes](inventario_imagenes.md) y
> [estado del Gate 3](pruebas/gate_3_estado.md) antes de usarla como estado actual.

Clave: **Pendiente** = sin entregable verificable; **Parcial** = existe una parte y faltan criterios. Las pruebas futuras indicadas son previstas, no resultados ejecutados. Un commit propuesto puede dividirse; no implica autorización para instalar paquetes. En tareas de campo o revisión humana, la evidencia requiere participación real.

## Etapa 1 — 24 puntos

| ID | Tarea y entregable | Pts | Estado, archivos y dependencias | Verificación y commit previsto |
|---|---|---:|---|---|
| E1-P2-01 | Inventario de fuentes y licencia por imagen | 2 | Parcial: `docs/inventario_imagenes.md` y `data/inventario_imagenes.json` reúnen cuatro fichas; ninguna imagen incorporada o validada | `tests/test_inventario_imagenes.py`; revisar derechos e identificación de cada imagen seleccionada (B1) |
| E1-P2-02 | Protocolo de captura y consentimiento | 2 | Parcial: `docs/protocolo_captura.md` y `docs/formato_consentimiento_imagenes.md` son borradores; falta revisión y aplicación real | Revisión institucional y constancias reales; `docs(vision): definir protocolo de captura` (B1) |
| E1-P2-03 | Especialista, 3–5 clases y rechazo | 2 | Parcial: `configs/clases.yaml` y `docs/catalogo_especies_vision.md` son borradores; faltan reunión, criterios y acta | `tests/test_catalogo_vision.py`; acta y criterios validados por especialista (B1) |
| E1-P2-04 | Campaña 1, ≥150 fotos y metadatos | 3 | Bloqueada: no hay fotos ni `metadata.csv`; existe contrato en `src/vision/metadatos.py` | `tests/test_metadatos_vision.py`; captura, licencias y consentimiento reales (B2) |
| E1-P2-05 | Herramienta y guía de anotación | 2 | Parcial: contrato, guía y XML importable para Label Studio; falta instalar/configurar el proyecto con imágenes autorizadas | `tests/test_guia_anotacion_vision.py` y `tests/test_label_studio_config.py`; comprobar proyecto y guía con datos reales (B1/B2) |
| E1-P2-06 | Anotación doble y κ | 3 | Parcial: contrato y cálculo en `src/vision/acuerdo.py`, plantilla y auditoría vacía; faltan fotos, dos anotadores y revisión | `tests/test_acuerdo_vision.py`; calcular κ y registrar discrepancias reales (B2) |
| E1-P2-07 | pHash, embeddings y exclusión de corruptas | 2 | Parcial: `src/vision/dedup.py` y `docs/depuracion_imagenes.md`; faltan ejecución, decisiones y embeddings reales | `tests/test_dedup_vision.py`; reporte y revisión sobre fotos autorizadas (B2) |
| E1-P2-08 | Splits agrupados por ejemplar y sesión | 2 | Parcial: `src/vision/splits.py`, plantilla y pruebas de no fuga; faltan metadatos y split reales | `tests/test_no_leakage_vision.py`; generar y revisar partición real (B2) |
| E1-P2-09 | ≥2 antecedentes de visión | 2 | Parcial: matriz y BibTeX con tres DOI verificados; falta contrastarlos con el experimento propio | `tests/test_antecedentes_vision.py`; añadir comparación experimental tras contar con fotos y splits (B1/B6) |
| E1-P2-10 | Datasheet de imágenes v0 | 2 | Parcial: `docs/datasheet_imagenes.md` describe la v0 sin dataset; faltan procedencia, distribución y exclusiones reales | `tests/test_datasheet_imagenes.py`; cotejar con metadatos, licencias y decisiones reales (B1/B2) |
| E1-P2-11 | Costo de error y métricas | 1 | Parcial: política y evaluador en `configs/criterios_vision.yaml` y `src/vision/metricas.py`; faltan especialista, umbrales y test real | `tests/test_metricas_vision.py`; revisar confusiones y metas justificadas (B1/B6) |
| E1-P2-12 | Catálogo de visualizaciones | 1 | Parcial: catálogo en `docs/ux/catalogo_visualizaciones.md`; faltan vistas integradas, datos de visión y revisión de interfaz | `tests/test_catalogo_visualizaciones.py`; revisar pregunta, fuente y estado de cada visual (C3) |

## Etapa 2 — 24 puntos

| ID | Tarea y entregable | Pts | Estado, archivos y dependencias | Verificación y commit previsto |
|---|---|---:|---|---|
| E2-P2-01 | Campaña 2, ≥350 fotos totales | 3 | Bloqueada: dataset y metadatos; captura y consentimiento | Conteo y variación real de clases, luz y ángulo; evidencia y punteros (B6) |
| E2-P2-02 | Auditoría final y κ | 2 | Bloqueada: `docs/auditoria_etiquetas.md`; anotación y especialista | Recalcular κ y acta de verificación; `docs(vision): cerrar auditoría de etiquetas` (B6) |
| E2-P2-03 | Rededuplicación y splits finales | 1 | Bloqueada: splits; dataset final | Ejecutar pruebas de no fuga y reporte real; `feat(vision): fijar particiones finales` (B2/B6) |
| E2-P2-04 | Referencias de comparación | 2 | Bloqueada: runs MLflow; fotos, splits y dependencias | Reproducir baseline y embeddings en validación/test; `feat(vision): evaluar referencias` (B6) |
| E2-P2-05 | ResNet18 y EfficientNet-B0 | 3 | Bloqueada: código de entrenamiento, checkpoints; fotos y dependencias autorizadas | Runs reproducibles, curvas y checkpoints; `feat(vision): entrenar modelos visuales` (B6) |
| E2-P2-06 | Selección de hiperparámetros | 2 | Bloqueada: tabla de experimentos; validación separada | Registrar ajustes usando solo validación; `feat(vision): seleccionar hiperparámetros` (B6) |
| E2-P2-07 | Test disjunto y métricas | 3 | Bloqueada: `eval/vision/resultados.json`, figuras; test real intacto | Recalcular macro-F1, recall, matriz, bootstrap, ángulo y luz; `feat(vision): evaluar test final` (B6) |
| E2-P2-08 | Calibración y rechazo | 2 | Parcial: `src/vision/calibracion.py` y guía con pruebas sintéticas; faltan logits, casos fuera de catálogo y umbral real | `tests/test_calibracion_vision.py`; curva y decisión de rechazo con validación real (B4/B6) |
| E2-P2-09 | Grad-CAM y galería de errores | 2 | Bloqueada: `docs/galeria_errores_vision.md`; modelo y fotos | Inspección de errores y sesgos con ejemplos reales; `feat(vision): generar explicaciones visuales` (B5/B6) |
| E2-P2-10 | ONNX y tiempos CPU/GPU | 1 | Bloqueada: modelo, dependencias y hardware | Comparar inferencias y medir tiempos; `feat(vision): exportar modelo` (B6) |
| E2-P2-11 | Model card y contrato `identificar_especie` | 2 | Parcial: contrato y estados en `src/vision/identificar.py`; faltan model card, acuerdo UI, modelo y validación real | `tests/test_vision_robustez.py`; acordar integración y validar con modelo (B3/C3) |
| E2-P2-12 | Página de mapa v0 con marcadores y coropleta | 1 | Parcial: `src/ui/maps.py` y `tests/test_mapa.py` sin versionar; vista aún no conectada; coropleta diferida por decisión de auditoría | Pruebas de cobertura y UI; `feat(mapa): calcular cobertura geográfica` (A1), integración coordinada posterior |

## Etapa 3 — 24 puntos

| ID | Tarea y entregable | Pts | Estado, archivos y dependencias | Verificación y commit previsto |
|---|---|---:|---|---|
| E3-P2-01 | Mapa final: capas, tiempo, comparación, 3D, popups y descarga | 3 | Parcial: `src/ui/maps.py`; coropleta diferida, capas y dependencias pendientes | Pruebas de filtros, animación y exportación; commits A2/A3 de mapa |
| E3-P2-02 | Mapa offline sin tiles | 2 | Parcial: HTML Plotly autónomo con GeoJSON local comprobado en navegador sin red; vista de la aplicación pendiente | Prueba de app sin red; `feat(mapa): exportar mapa autónomo` (A3) |
| E3-P2-03 | Dashboard C de visión | 3 | Pendiente: vista y modelo/galería reales, ficha autorizada | AppTest y contraste con resultados; `feat(vision): añadir panel de identificación` (C2) |
| E3-P2-04 | Laboratorio CV | 2 | Pendiente: vista, métricas reales | AppTest y cotejo con JSON de evaluación; `feat(vision): añadir laboratorio CV` (C2) |
| E3-P2-05 | Robustez de identificación | 2 | Parcial: validación de MIME, tamaño, corrupción y modelo ausente; faltan límites acordados y prueba desde UI | `tests/test_vision_robustez.py`; probar estados desde la aplicación (B3/C2) |
| E3-P2-06 | Casos difíciles reales | 2 | Bloqueada: imágenes difíciles autorizadas y modelo | Tabla de resultados reales por caso; `docs(vision): registrar casos difíciles` (B6) |
| E3-P2-07 | AppTest de mapa y visión | 2 | Pendiente: vistas integradas y fixtures de muestra | AppTest de estados vacíos y con muestra en CI; `test(ui): cubrir mapa y visión` (C2) |
| E3-P2-08 | Mapa estático y mosaico Grad-CAM | 2 | Parcial: descarga PNG en navegador; faltan generación automatizada y mosaico con resultados reales | Generación reproducible y revisión visual; `feat(reporte): generar figuras de mapa y visión` (A3/C3) |
| E3-P2-09 | Capítulos V y VI: visión y mapa | 3 | Pendiente: borradores; implementación y resultados reales | Cotejo con artefactos y limitaciones; `docs(vision): redactar implementación y resultados` (C3) |
| E3-P2-10 | ≥5 tareas de agente con imágenes | 3 | Bloqueada: `eval/agente_tareas_cv.csv`; imágenes reales e integración | Ejecutar tareas normales, difíciles e inválidas; `test(agente): añadir tareas de visión` (C1/C3) |

## Etapa 4 — 24 puntos

| ID | Tarea y entregable | Pts | Estado, archivos y dependencias | Verificación y commit previsto |
|---|---|---:|---|---|
| E4-P2-01 | Galería y matriz de errores | 2 | Bloqueada: evaluación real | Cotejar galería y recall con resultados; `docs(vision): analizar errores finales` (C3) |
| E4-P2-02 | Evidencia del escenario 1 | 3 | Bloqueada: `docs/pruebas/escenario_1.md`; agente, RAG y modelo integrados | Registrar entradas, nodos, salida, citas y log reales; `docs(escenario): evidenciar identificación visual` (C3) |
| E4-P2-03 | Prueba visual en feria | 3 | Bloqueada: pantalla y entorno reales | Checklist, fotos, legibilidad y tiempos observados; `docs(ux): registrar prueba de feria` (C3) |
| E4-P2-04 | Conclusiones del objetivo 3 | 2 | Bloqueada: resultados reales | Cotejo de conclusiones con evaluación; `docs(vision): discutir resultados` (C3) |
| E4-P2-05 | Manual de usuario y guiones | 3 | Pendiente: `docs/manual_usuario.md`; UI y escenarios integrados | Seguir guiones y cotejar capturas; `docs: elaborar manual de usuario` (C3) |
| E4-P2-06 | Vídeo de 3–5 min | 3 | Bloqueada: sistema integrado y grabación real | Revisar duración, rutas y continuidad; evidencia audiovisual (C3) |
| E4-P2-07 | Anexos: datasheet, model card, consentimientos | 2 | Bloqueada: documentación y consentimientos reales | Cotejar anexos y tratamiento de datos sensibles; `docs(vision): completar anexos` (C3) |
| E4-P2-08 | Sesión 2 de comprensión visual y SUS | 2 | Bloqueada: usuarios y sesión real | Registrar tareas, tiempos y respuestas reales; `docs(ux): registrar comprensión visual` (C3) |
| E4-P2-09 | Póster y QR | 2 | Bloqueada: capturas y cifras reales | Revisar legibilidad y cotejo con artefactos; `docs: elaborar póster` (C3) |
| E4-P2-10 | Ensayo de preguntas 1 y 5 | 1 | Bloqueada: ensayo real | Registrar fecha y notas; `docs: registrar ensayo de sustentación` (C3) |
| E4-P2-11 | Auditoría de cifras del Integrante 3 | 1 | Bloqueada: capítulos y evidencias del Integrante 3 | Checklist firmado contra fuentes; `docs: registrar cotejo de cifras` (C3) |

## A1: contrato y validación actual

`volumen_por_puerto` aplica especie y periodo, conserva la selección de puerto para resaltar y no para excluir el resto. `tabla_puertos` distingue dato observado y ausente; `resumen_cobertura` calcula el porcentaje sobre toneladas observadas, sin inventar ubicaciones. Un total sin observaciones es `None`, mientras que un cero observado es `0`. Las coordenadas proceden de `src/geo/loaders.py` y son referenciales. Con el agregado local completo (2022-01 a 2026-07) se calcularon 652 619,629 TMB, de las cuales 192 732,348 son ubicables (29,53 %); 459 887,281 TMB quedan sin ubicación. Estos valores dependen del corte local y no sustituyen un aviso visible en la aplicación.

La vista v2 y su aviso/tabla todavía no están conectados a `app.py`; la v1 se conserva. Su integración requiere coordinación con el Integrante 4. La coropleta queda diferida hasta disponer de polígonos y soporte adecuados; por ello E2-P2-12 y E3-P2-01 siguen parciales. No se ha instalado ninguna dependencia. `uv.lock` afecta una etapa DVC congelada y cualquier cambio debe coordinarse.

## A2: tiempo y comparación

`figura_puertos_mensual(datos, filtros, geografia, limite=None, fuente="")` devuelve una figura Plotly con un cuadro por mes, botones y deslizador. Conserva los meses sin observaciones, distingue ceros y ausencias, usa una escala de marcadores fija para todo el periodo e informa la cobertura de volumen y las toneladas sin coordenadas de cada mes. No imputa posiciones. `series_mensuales(datos, filtros, puertos)` devuelve `fecha`, `puerto` y `toneladas`; `figura_comparacion(datos, filtros, puerto_a, puerto_b, fuente="")` grafica dos series sin unir huecos. Ambas aplican periodo y especie, ignoran el filtro de puerto para permitir comparar y admiten puertos sin coordenadas. El periodo debe estar ordenado y abarcar hasta 60 meses; la comparación requiere dos nombres distintos. La selección de puertos, el detalle interactivo en la aplicación y la integración con la vista aún están pendientes. Las funciones cubren parcialmente E3-P2-01; no satisfacen por sí solas sus demás capas, descarga ni coropleta.

## A3a: HTML autónomo sin red

`html_mapa_offline(figura)` devuelve un documento HTML con Plotly y los cuadros integrados, sin autoarranque; acepta figuras cartesianas `scatter` y rechaza imágenes y otros tipos de capa. Su política de seguridad bloquea conexiones externas. El botón de cámara descarga un PNG del estado visible; no equivale a una generación automatizada ni acredita resolución de impresión. Abrir el HTML no necesita servidor, tiles ni conexión. El documento puede pesar varios megabytes porque incluye Plotly. La vista de Streamlit, el selector de capas, las columnas 3D y el mapa estático generado por código quedan pendientes.

Para reproducir la prueba con los datos locales y el entorno Python ya instalado, desde la raíz:

```powershell
.\.venv\Scripts\python.exe -c "from pathlib import Path; import pandas as pd; from src.geo.loaders import cargar_puertos,cargar_limites,LIMITE_PIURA; from src.data.monitoreo import Filtros; from src.ui.maps import figura_puertos_mensual,html_mapa_offline; d=pd.read_parquet('data/aggregates/desembarques_mensuales.parquet'); f=Filtros(inicio='2025-01',fin='2025-03',especie='POTA'); g=figura_puertos_mensual(d,f,cargar_puertos(),limite=cargar_limites(LIMITE_PIURA),fuente='DIREPRO Piura'); Path('.pytest_cache/a3_offline.html').write_text(html_mapa_offline(g),encoding='utf-8')"
```

Con Node y Playwright disponibles, configura `NODE_PATH` con la carpeta que contiene el paquete `playwright` y ejecuta:

```powershell
node tests/manual/verificar_mapa_offline.cjs .pytest_cache/a3_offline.html 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
```

El navegador se ejecuta con el contexto offline y el script comprueba render, cambio de cuadro y aviso, ausencia de peticiones HTTP y firma PNG. En la verificación local pasó con Edge y Playwright del runtime de Codex, fuera del sandbox por una limitación al abrir el navegador dentro de él. Esto no constituye todavía la prueba offline de la app Streamlit completa (E3-P2-02).

## A3b: dependencias autorizadas

Se declaró `pydeck>=0.9.3` para las futuras columnas 3D y `kaleido>=1.0` para generar imágenes estáticas desde Plotly. El lock resolvió pydeck 0.9.3 y kaleido 1.5.2; también incorporó choreographer 1.4.0, logistro 2.0.1 y simplejson 4.3.0. Se verificó una exportación PNG de Plotly con Kaleido usando Edge local mediante `BROWSER_PATH`. El navegador requerido para la exportación debe estar disponible en el equipo; aún no se ha generado una figura del mapa para el informe.

`dvc status` advierte que `evaluacion_ml` está congelada y por eso no muestra sus dependencias. La huella MD5 actual de `uv.lock` (`eb665b251d481fecef7e683a77fb0ba1`) difiere de la registrada en `dvc.lock` (`cc9460b93abd05d373eca1c311f49306`): coordinar con el Integrante 1 antes de cualquier reproducción o actualización de esa etapa. El estado también informa los tres archivos de datos como ausentes de la caché DVC, situación previamente documentada; no significa por sí misma que falten los archivos de trabajo. No se ejecutó ni regeneró el modelo ML.

## A3c: columnas 3D

`mapa_columnas_3d(geografia, volumen, limite=None)` devuelve un objeto `pydeck.Deck`, el resumen de cobertura y la tabla de puertos sin ubicación. El mapa usa `map_style=None`, acepta el límite local con CRS declarado y dibuja columnas solamente para toneladas positivas. La altura es una representación visual proporcional a TMB, no una altura física. La tabla y el resumen deben mostrarse junto al mapa al integrarlo: las columnas por sí solas no muestran los volúmenes sin coordenadas ni distinguen ceros y ausencias. La vista Streamlit, la selección de capas, la escala visual ajustable y la comprobación integral sin conexión de pydeck siguen pendientes. La especificación sin mapa base no demuestra por sí sola que el componente completo pueda cargar todos sus recursos sin red.

## A3d: mapa estático para informe

`figura_mapa_informe(datos, filtros, geografia, limite=None, fuente=...)` genera una figura estática para el periodo y la especie elegidos con fuente, cobertura de volumen y toneladas sin coordenadas visibles. Como el mapa general, ignora el filtro de puerto para representar todos los puertos. `png_mapa_informe(figura)` devuelve los bytes PNG usando Kaleido y un navegador local disponible; produce 2400 × 1600 píxeles y rechaza figuras animadas para evitar exportar un mes equivocado. El tamaño físico y los DPI dependen de cómo se inserte la imagen; no se afirma automáticamente una resolución de impresión.

Se generó y revisó visualmente un PNG con POTA, enero–marzo de 2025, límites locales y fuente DIREPRO Piura. La exportación no conecta aún la imagen al informe ni sustituye la tabla de puertos sin coordenadas. El mosaico Grad-CAM requiere un modelo y fotos reales; E3-P2-08 permanece parcial.

AppTest en el sandbox quedó bloqueado al crear el socket local del bucle asyncio de Windows (`socket.accept` en `_fallback_socketpair`), antes de ejecutar la app; fuera del sandbox la suite de 49 pruebas pasó, incluida esa prueba. La auditoría también registró que la prueba pasaba antes de A1. Esto apunta a una limitación del sandbox y no demuestra una regresión del mapa. Ruff global tiene nueve observaciones previas en archivos del Integrante 1; no se modificaron.
