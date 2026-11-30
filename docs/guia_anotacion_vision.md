# Guía de anotación visual

**Estado:** guía operativa inicial; las etiquetas y rasgos diagnósticos requieren revisión de especialista antes de usarse como verdad de referencia.

## Herramienta y formato

El formato de tareas es compatible con proyectos de clasificación de imagen de Label Studio (`configs/label_studio_vision.xml`). Cada tarea debe señalar un archivo local autorizado y su `image_id`; la exportación se puede generar con `src.vision.annotations.exportar_tareas` y requiere configurar en Label Studio el directorio local `data/raw/images/`. Exportar resultados como JSON y conservar el original de anotación, el identificador seudonimizado de anotador y la versión de clases. No almacenar nombres personales en las exportaciones compartidas.

## Campos

### Preparación local de Label Studio

Instala Label Studio en un entorno de anotación separado (`python -m pip install
label-studio`). Genera tareas mediante `exportar_tareas(metadata,
Path("data/raw/images"), Path("eval/vision/tareas_label_studio.json"))` desde
`src.vision.annotations`. Después, desde la raíz del repositorio, habilita la
lectura local y arranca el servidor:

```powershell
$env:LABEL_STUDIO_LOCAL_FILES_SERVING_ENABLED = "true"
$env:LABEL_STUDIO_LOCAL_FILES_DOCUMENT_ROOT = (Resolve-Path "data/raw/images").Path
label-studio start
```

Crea un proyecto de clasificación de imagen y pega
`configs/label_studio_vision.xml` en su configuración de etiquetas. Importa el
JSON generado y exporta anotaciones en JSON. Conserva la exportación original,
la versión de clases y un identificador seudonimizado de cada anotador. Mantén
el servicio en localhost; no expongas el directorio de imágenes a una red. El
flujo está preparado, pero no hay proyecto importado porque el inventario está
vacío.

- **Especie:** una clase propuesta en `configs/vision_clases.yaml`, `NO_IDENTIFICABLE` o `PENDIENTE_REVISION`. No inferir etiquetas por el nombre del archivo.
- **Ángulo:** lateral, dorsal, detalle de cabeza, detalle de aleta/estructura o otro.
- **Iluminación:** difusa, mixta, baja o reflejo fuerte.
- **Calidad:** evaluable o no evaluable; si no, seleccionar causa (borrosa, exposición, oclusión, recorte, múltiples ejemplares, resolución, corrupción, otra).
- **Ejemplar/sesión:** usar IDs de metadatos sin alterarlos.
- **Confianza de anotación:** segura, probable o dudosa; no sustituye revisión taxonómica.
- **Evidencia y discrepancia:** nota breve sin datos personales.

## Procedimiento de concordancia

1. Dos personas anotan independientemente una misma muestra, sin ver la etiqueta de la otra.
2. Comparar etiquetas, registrar matriz de discrepancias y Cohen's Kappa solo sobre el subconjunto y política previamente declarados.
3. Un especialista resuelve taxonomía cuando corresponda; conservar ambas etiquetas iniciales y la decisión adjudicada.
4. No mover fotos correlacionadas entre entrenamiento, validación y test. La partición se hace por componentes de ejemplar/sesión.
5. Marcar la etiqueta como pendiente si la resolución no es posible; no forzar una clase.

La herramienta de cálculo de acuerdo debe reportar n y clases incluidas junto con Kappa. No hay anotaciones disponibles aún, por lo que no se reporta un coeficiente.
