# Bitácora del Integrante 1 · Datos y ML

Actualización del 28/11/2026 sobre la rama `data/etapa1`.
Los estados corresponden a la verificación técnica. El propietario indicó que la
base del equipo se publicará directamente. La revisión cruzada académica se registra
por separado en el [acta de auditoría](auditoria_cifras_ml.md).

## Etapa 1

| ID | Evidencia | Estado local |
|---|---|---|
| E1-P1-01 | [Inventario tabular y ambiental](inventario_datos_tabulares.md) | DIREPRO y NOAA verificados para el piloto |
| E1-P1-02 | [Informe y tablas de viabilidad](informe_viabilidad.md) | Tres series regionales con 55 meses |
| E1-P1-03 | [Calendario oficial](calendario_veda.md) | Tres medidas en el corte congelado y cuatro medidas adicionales verificadas |
| E1-P1-04 | [Ingesta](../src/data/ingest_tabular.py) y punteros DVC | 4.653 filas reproducidas y 50 sin especie separadas |
| E1-P1-05 | [Esquema y pruebas](../tests/test_esquemas.py) | Validado |
| E1-P1-06 | [Notebook](../notebooks/01_eda.ipynb) y [conclusiones](eda_conclusiones.md) | Ejecutado, con STL y comparación ambiental |
| E1-P1-07 | [Datasheet y diccionario](datasheet_tabular.md) | Actualizado con procedencia, ODC-BY y TMB |
| E1-P1-08 | [Fuentes geoespaciales](capa_geoespacial_piura.md) | Límite y nueve ubicaciones de referencia. Seis puntos sin coordenadas |
| E1-P1-09 | [Matriz](matriz_filas_integrante1.md) y [BibTeX](antecedentes_ml.bib) | Dos publicaciones verificadas. Importación a Zotero compartido pendiente |
| E1-P1-10 | [Costo de error y métricas](metricas_aceptacion.md) | Criterios técnicos y resultados documentados. Umbral operativo pendiente de acuerdo |
| E1-P1-11 | [Capítulo IV](informe_parcial_cap4_datos_ml.md) | Diseño y decisiones actualizados |
| E1-P1-12 | [Catálogo de visualizaciones](ux/catalogo_visualizaciones.md) | Preguntas, fuentes y ubicaciones de los paneles documentadas |

## Etapa 2

| ID | Evidencia | Estado local |
|---|---|---|
| E2-P1-01–02 | [Variables](../src/ml/features.py), [split](../data/splits/ml_split.json) y [pruebas](../tests/test_ml_robustez.py) | Rezagos y splits verificados. Bandera sin observaciones en formación por cobertura de normas |
| E2-P1-03–06 | [Baseline](../src/ml/baseline.py), [pipeline](../src/ml/pipelines.py), [selección](../eval/ml/seleccion.json) y [registro](../eval/ml/registro_mlflow.json) | Baseline, RF y GBR ejecutados con tres ventanas. Dos estudios Optuna |
| E2-P1-07–10 | [Evaluación](../eval/ml/resultados.json), [figuras](figuras/) y [model card](model_card_ml.md) | Test, bandas, SHAP, permutación y registro MLflow v1. Uso experimental |
| E2-P1-11–12 | [Pronóstico](../src/ml/pronostico.py), [agregados DVC](../dvc.yaml) y [gráficos](../src/ui/charts.py) | Contrato Pydantic y datos observados en el tablero |

## Etapa 3

| ID | Evidencia | Estado local |
|---|---|---|
| E3-P1-01–03 | [Aplicación Streamlit](../app.py) | Desembarques, Pronóstico y Laboratorio ML. Error desglosado a escala regional por especie y mes |
| E3-P1-04–07 | [Monitoreo](../src/data/monitoreo.py), [pruebas de filtros](../tests/test_monitoreo_dashboard.py), [robustez](../tests/test_ml_robustez.py) y [cobertura](../eval/cobertura_ml.json) | Pruebas locales y estado compartido |
| E3-P1-08 | [Manual y tiempos](manual_tecnico.md) | Agregado en DVC, stage de evaluación congelado y caché comprobada |
| E3-P1-09–10 | [Capítulos V a VII](informe_datos_ml_cap5_7.md) y [tareas del agente](../eval/agente_tareas_ml.csv) | Seis tareas ejecutadas contra el flujo LangGraph del piloto |

## Etapa 4

| ID | Evidencia | Estado local |
|---|---|---|
| E4-P1-01–03 | [Errores](../eval/errores_test.csv), [Escenario 2](pruebas/escenario_2.md) y [latencias](manual_tecnico.md) | Residuos, banda, pantalla real y traza. Medidas de grafo y ejecución en Edge |
| E4-P1-04–07 | [Conclusiones](informe_datos_ml_cap5_7.md), [manual](manual_tecnico.md), [figuras](figuras/) y [anexos](model_card_ml.md) | Comprobados con la evaluación final |
| E4-P1-08 | [Auditoría](auditoria_cifras_ml.md) | Evidencia local revisada. Firma y cifras del Integrante 2 pendientes |
| E4-P1-09 | [Sesión 1 y SUS](prueba_usuarios.md) | Guion disponible. Sesión pendiente de participantes |
| E4-P1-10–11 | [Póster y abstract](poster_abstract_ml.md), [nota de ensayo](ensayo_sustentacion_ml.md) | Contenido listo. Sustentación oral pendiente del equipo |
