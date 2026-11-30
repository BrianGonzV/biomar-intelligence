# Auditoría de etiquetas de visión

**Estado: plantilla; no se han calculado resultados reales.** Relacionada con E1-P2-06 y E2-P2-02 del Plan Maestro v3. La existencia de este archivo y de `src/vision/acuerdo.py` no demuestra anotación doble, revisión de especialista ni un valor válido de κ.

## Registro pendiente de completar con evidencia

| Campo | Valor real |
|---|---|
| Fecha de exportación | Pendiente |
| Plataforma y versión | Pendiente |
| Versión de `configs/label_studio_vision.xml` | Pendiente |
| Tamaño de muestra | Pendiente |
| Anotador A (seudónimo) | Pendiente |
| Anotador B (seudónimo) | Pendiente |
| Criterio de selección de imágenes | Pendiente |
| κ de Cohen para `taxon` | Pendiente |
| Acuerdo observado | Pendiente |
| Especialista que concilia | Pendiente |

## Formato canónico para el cálculo

`data/plantillas/anotaciones_vision.csv` define cuatro columnas: `imagen_id`, `anotador_id_pseudonimo`, `ronda` y `taxon`. La exportación de cada anotador se conserva por separado; cada archivo debe contener un único anotador y una única ronda. Solo se permiten las clases del catálogo vigente y `no_identificable`.

`calcular_acuerdo_taxonomico` rechaza imágenes duplicadas, anotadores iguales, conjuntos distintos, taxones ajenos al catálogo y muestras con una sola clase observada. Antes de conciliar, devuelve el acuerdo observado, κ y las discrepancias con sus dos propuestas. No modifica anotaciones ni selecciona una etiqueta final.

## Protocolo de ejecución cuando existan datos

1. Exportar ambas rondas antes de que un anotador vea la respuesta de la otra persona.
2. Normalizar cada exportación al formato canónico sin incluir datos personales ni ubicaciones precisas.
3. Verificar que ambas contienen el mismo conjunto de `imagen_id` y ejecutar la validación/cálculo.
4. Adjuntar a esta auditoría el resultado, el tamaño de muestra, versiones de catálogo/interfaz y las rutas de las exportaciones originales según la política de almacenamiento acordada.
5. Recién entonces revisar discrepancias con el especialista; conservar las rondas originales y crear una salida conciliada separada.

No se define todavía un umbral de κ. Debe acordarse con el especialista según las consecuencias de confundir especies y documentarse antes de usar etiquetas para entrenar o evaluar un modelo.
