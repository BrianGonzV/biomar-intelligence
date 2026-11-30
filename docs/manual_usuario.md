# Manual de usuario — visión y mapas

**Estado:** guía del panel implementado; el identificador no puede predecir hasta instalar un artefacto visual entrenado y calibrado.

## Abrir la aplicación

Desde la raíz, sincroniza el entorno y ejecuta `uv run streamlit run app.py --server.address 127.0.0.1`. Recupera datos DVC según `docs/manual_tecnico.md`. En la navegación lateral aparecen los paneles tabulares existentes y el nuevo panel **Visión**.

## Usar la vista de visión

1. Selecciona una imagen JPG/JPEG, PNG o WEBP de hasta 20 MB. Usa solo una fotografía cuyo uso esté autorizado.
2. Revisa la vista previa. El sistema verifica formato, tamaño y legibilidad del archivo.
3. Si no existe checkpoint, la interfaz lo indica y no presenta una especie. Cuando exista, el resultado puede ser `ok`, `noevaluable`, `fuerade_catalogo`, `modelo_no_cargado` o `error_inferencia`.
4. Revisa la clase propuesta, confianza calibrada (si la calibración existe), top-k, avisos y visualización Grad-CAM. Grad-CAM indica regiones que influyeron en el modelo, no confirma rasgos de especie.
5. Trata toda predicción como apoyo experimental que requiere revisión humana; descarga el JSON si necesitas conservar la traza del resultado.

No se incluye fotografía de referencia en el proyecto. La comparación visual con una ficha taxonómica queda pendiente de una imagen cuya licencia de uso y especie hayan sido verificadas.

## Usar el mapa

En el panel **Mapa**, conserva puerto, especie y periodo deseados en los filtros compartidos. Selecciona marcadores, animación mensual, columnas 3D o coropleta Piura. La comparación de dos puertos aparece si la selección contiene al menos dos. Descarga HTML interactivo o PNG en la vista de marcadores. La capa usa datos locales y no necesita teselas cartográficas remotas.

La coropleta colorea el único polígono departamental disponible por volumen total de Piura; no compara unidades subregionales. Ubicaciones sin coordenadas verificadas quedan fuera del mapa, pero permanecen en la tabla. No interpretar coordenadas de localidad como punto exacto de desembarque.

## Límites actuales

No hay fotos de dataset, etiquetas expertas, modelo entrenado ni métricas de visión. Por ello el panel muestra el estado del artefacto ausente, y la evaluación visual y Grad-CAM no están validadas. Las mediciones cartográficas requieren observaciones y los puntos tienen procedencia/precisión descrita en `docs/capa_geoespacial_piura.md`.
