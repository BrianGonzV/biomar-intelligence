# Datos de imágenes del proyecto

El repositorio solo incluye la plantilla vacía `metadata.csv`. Archivos fotográficos se ignoran por defecto para evitar publicar imágenes sin revisar autorización y licencia. Agrega material a un almacenamiento aprobado (DVC o repositorio privado) solo después de verificar los derechos y consentimientos; no desactives este resguardo sin revisar cada archivo.

`file_path` se resuelve desde esta carpeta. Ejecuta `uv run python -m src.vision.prepare` para producir auditoría, candidatos de duplicado y, si hay grupos/clases suficientes, `data/splits/vision_split.csv`.
