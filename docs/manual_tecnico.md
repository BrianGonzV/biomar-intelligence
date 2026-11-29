# Manual técnico de datos y ML (E4-P1-05)

## Datos y DVC

Se usa Python 3.12 y `uv.lock`. Ejecuta los comandos desde la raíz. Los punteros
DVC fijan el CSV original, el Parquet procesado y el agregado. El split y los
insumos exógenos pequeños se guardan en Git y sus huellas quedan en el lock
de DVC y el manifiesto de evaluación.

```powershell
uv sync --locked
uv run dvc checkout
uv run dvc status
```

En un clon nuevo, descarga `biomar-piura-2026-07.zip` de la
[entrega de datos de GitHub](https://github.com/BrianGonzV/biomar-intelligence/releases/tag/datos-piura-2026-07)
con una cuenta que tenga acceso al repositorio. El ZIP incluye el CSV original,
los dos Parquet en sus rutas del proyecto y sus tres objetos de caché DVC.
Extráelo desde la raíz y verifica las huellas.

```powershell
uv run python -m zipfile -e ruta/al/biomar-piura-2026-07.zip .
uv run dvc status
```

Para reconstruir los derivados, usa el CSV del ZIP o descarga el [CSV oficial de julio de 2026](https://www.datosabiertos.gob.pe/dataset/volumen-de-desembarque-mensual-de-recursos-hidrobiol%C3%B3gicos-por-puerto-y-por-especie-en-la-2)
y guárdalo como `data/raw/piura_desembarque_2026-07.csv`. Compara su MD5 con
`data/raw/piura_desembarque_2026-07.csv.dvc`. GitHub hospeda el ZIP como activo de la
entrega. Los punteros y el lock quedan en Git.

```powershell
uv run python -m src.data.ingest_tabular
uv run dvc repro agregados
uv run pytest --cov=src.data --cov=src.ml --cov-report=term-missing
```

La [ficha tabular](datasheet_tabular.md) explica campos, unidades y faltantes. El filtro de
puerto actúa sobre referencias históricas y observaciones. El pronóstico conserva la escala
regional con pota, concha de abanico y merluza. Los puntos privados anónimos figuran en la tabla.

## Experimento ML

`data/splits/ml_split.json` preserva entrenamiento, validación, test y las ventanas
de Optuna. La evaluación de un paso usa valores previos al mes objetivo, incluidos
los meses ya observados durante el test. El gap evita que ese mes entre en el ajuste
del fold. El protocolo supone la disponibilidad de las observaciones anteriores a
cada objetivo y utiliza el mismo supuesto en los tres modelos.

La etapa DVC `evaluacion_ml` queda congelada. Para una reproducción independiente usa
una carpeta vacía. El script conserva la salida anterior y comprueba que la carpeta
elegida carece de un resultado reservado previo.

```powershell
uv run python -m src.ml.entrenar --salida eval/reproduccion --trials 16
uv run python -m src.ml.entrenar --solo-registro
uv run python -m src.ml.evidencia
```

`--solo-registro` reconstruye el tracking y el registro SQLite local de MLflow con
las métricas persistidas. El producto registrado centraliza el estimador y su
preprocesamiento. El joblib empaqueta además el baseline y los intervalos. Usa
artefactos generados por el repositorio.

## Contratos de integración

- `src.ml.pronostico.pronosticar_desembarque(especie, mes, puerto=None)` devuelve
  `Pronostico` Pydantic. El mes usa formato AAAA-MM. Devuelve un estado de negocio para
  falta de historial, fuera de rango y artefacto ausente. Los errores de formato se
  notifican como `ValidationError`.
- `src.data.monitoreo.generar_reporte_monitoreo(periodo)` recibe un mes o filtros de
  inicio y fin, con puerto y especie opcionales. Devuelve `ReporteMonitoreo`.
- `src.core.escenario_ml.escenario_ml.invoke(entrada)` recibe especie, mes y puerto.
  Devuelve proyección, monitoreo de referencia, fragmentos oficiales y traza. La
  versión de este piloto usa un corpus local regulatorio de tres fichas y una
  síntesis determinista.

## Rendimiento local (E3-P1-08 y E4-P1-03)

Se hicieron 30 repeticiones por operación después de un calentamiento en Windows.
El cronómetro del escenario cubre el grafo, el acceso al modelo y la recuperación
local. En Edge local se midieron diez repeticiones desde el clic en «Ejecutar escenario»
hasta que apareció el resultado. Los valores pueden cambiar según la máquina.

| Operación | Mediana (ms) | P95 (ms) |
|---|---:|---:|
| Lectura del Parquet agregado | 2,56 | 3,55 |
| Filtro y resumen del tablero | 4,36 | 4,89 |
| Acceso al modelo en caché | 0,03 | 0,06 |
| Grafo del Escenario 2 | 66,55 | 107,74 |
| Escenario 2 en Edge local | 414,71 | 452,04 |

La app cachea agregados y resultados con invalidación por modificación del archivo.
El servicio de pronóstico reutiliza el modelo y la tabla procesada en el proceso.
[Mediciones del grafo y datos](../eval/tiempos_ml.json) ·
[Mediciones del navegador](../eval/tiempos_navegador_escenario_2.json)

La batería local pasó 40 pruebas. La cobertura fue de 100 % en esquemas, 96 % en
variables, 93 % en monitoreo y 83 % en pronóstico. El aviso de scikit-learn sobre
la columna de veda corresponde a una variable sin observaciones durante el ajuste.
[Informe de cobertura](../eval/cobertura_ml.json)
