# Depuración de imágenes del piloto de visión

**Estado: infraestructura validada con archivos sintéticos; sin ejecución sobre el dataset real.** Relacionada con E1-P2-07 del Plan Maestro v3. No se han eliminado imágenes ni calculado embeddings de fotos reales.

`src/vision/dedup.py` realiza tres controles independientes:

- SHA-256 agrupa archivos idénticos byte a byte.
- pHash de 64 bits genera candidatos visualmente parecidos y comunica su distancia de Hamming.
- `candidatos_por_embedding` compara vectores ya calculados mediante similitud coseno; no descarga ni ejecuta modelos.

La función `analizar_imagenes` separa archivos ilegibles o corruptos del conjunto válido y registra el tipo de error. No borra, mueve ni asigna una etiqueta final a ningún archivo. Los duplicados perceptuales y por embedding son **candidatos para revisión humana**, no una decisión automática de exclusión.

Cada grupo de duplicados exactos se compara perceptualmente mediante un único representante para evitar repetir el mismo candidato con copias byte a byte idénticas.

## Uso con el dataset real

1. Ejecutar el análisis sobre rutas autorizadas, conservando el informe generado junto con la versión del código y los parámetros usados.
2. Revisar manualmente cada grupo SHA-256 y cada par perceptual. Documentar si se conserva, retiene o excluye y por qué.
3. Elegir el umbral de Hamming a partir de ejemplos reales de la campaña; el valor predeterminado (`8`) solo es un punto de partida técnico, no un criterio validado de calidad.
4. Cuando exista un modelo aprobado, calcular embeddings por versión de modelo y documentar el umbral de similitud. No mezclar vectores de modelos distintos.
5. Excluir del entrenamiento solo los archivos aprobados para exclusión, pero conservar su metadato y motivo. Recalcular el reporte antes de fijar los splits.

Pillow ya forma parte del entorno bloqueado. Esta implementación no añadió `imagehash`, modelos ni cambios a `pyproject.toml` o `uv.lock`; por ello cualquier reemplazo posterior por una biblioteca especializada debe aprobarse y verificarse antes de alterar resultados.
