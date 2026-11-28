# Bitácora Etapa 1: Integrante 1 (Datos y ML)

Para pegar en `docs/bitacora.md`. Completa las horas. Los puntos solo cuentan cuando el PR esté
aprobado por otro integrante.

| ID | Tarea | Pts | Estado | Evidencia |
|---|---|---|---|---|
| E1-P1-01 | Inventario de fuentes tabulares | 2 | borrador listo; falta verificar fuentes 2, 3, 5, 7 y 8 | `docs/inventario_datos_tabulares.md` |
| E1-P1-02 | Prueba de viabilidad | 2 | hecha; falta que el equipo cierre la decisión de alcance | `docs/informe_viabilidad.md`, `docs/tabla_viabilidad_*.csv` |
| E1-P1-03 | Calendario de veda | 1 | pendiente: depende de las especies definidas | `docs/calendario_veda.md` (plantilla) |
| E1-P1-04 | Ingesta y consolidación | 3 | hecha; pendiente de aprobación del PR | `src/data/ingest_tabular.py`, `.dvc` del raw y del parquet |
| E1-P1-05 | Esquema pandera | 2 | hecha | `src/data/schemas.py`, `tests/test_esquemas.py` |
| E1-P1-06 | EDA | 3 | notebook y figuras listos; falta revisar y escribir conclusiones propias | `notebooks/01_eda.ipynb`, `docs/eda_conclusiones.md` |
| E1-P1-07 | Datasheet y diccionario | 2 | borrador completo; falta confirmar licencia y `FECHA_CORTE` | `docs/datasheet_tabular.md` |
| E1-P1-08 | Capa geoespacial | 2 | código y plantilla de 15 puntos; faltan coordenadas de fuente oficial | `src/geo/loaders.py`, `data/geo/puertos.csv` |
| E1-P1-09 | Antecedentes | 2 | 2 verificados en la página de la revista; falta abrir DOI y pasar a Zotero | `docs/antecedentes_ml_candidatos.md`, `docs/matriz_filas_integrante1.md` |
| E1-P1-10 | Costo de error y métricas | 1 | borrador | `docs/metricas_aceptacion.md` |
| E1-P1-11 | Informe parcial (datos y ML) | 2 | borrador | `docs/informe_parcial_cap4_datos_ml.md` |
| E1-P1-12 | Catálogo de visualizaciones | 2 | borrador | `docs/ux/catalogo_visualizaciones.md` |

Incidencias:
- El archivo de Piura trae números con coma de miles sin comillas (169 filas); la ingesta lo corrige.
- 50 filas sin especie ni volumen: se separan en `data/processed/puntos_mes_sin_especie.csv` y queda pendiente confirmar su significado.
- Jurel, caballa, bonito y anchoveta casi no aparecen en esta fuente; hay que cerrar el alcance con el equipo.
