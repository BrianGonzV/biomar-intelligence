# Protocolo de captura de imágenes de recursos hidrobiológicos

**Estado:** instrumento preparado; no acredita que se haya realizado una campaña ni que existan consentimientos.

## Objetivo

Recopilar fotografías trazables de ejemplares reales para estudiar la clasificación visual de las clases propuestas en `configs/vision_clases.yaml`. La etiqueta de especie debe provenir de una fuente verificable y su revisión por especialista debe registrarse; una predicción del modelo no valida una etiqueta.

## Preparación y seguridad

- Solicitar permiso explícito de la persona responsable del ejemplar/espacio y completar el formato de consentimiento antes de tomar o publicar imágenes identificables.
- No capturar rostros, documentos, matrículas ni información personal innecesaria. No incluir coordenadas precisas de instalaciones sensibles en EXIF.
- Asignar un `specimen_id` y un `session_id` opacos antes de la captura; no usar nombres de personas.
- Registrar procedencia, autorización/licencia, fecha y etiqueta propuesta en `data/raw/images/metadata.csv`.
- No mezclar imágenes tomadas en una secuencia del mismo ejemplar con divisiones distintas: el split se agrupa por ejemplar y sesión.

## Tomas recomendadas por ejemplar

1. **Lateral:** cuerpo completo, cámara perpendicular al eje longitudinal, aletas y cabeza visibles.
2. **Dorsal:** vista desde arriba, sin recortar los extremos.
3. **Cabeza y caracteres diagnósticos:** acercamiento nítido a cabeza, boca y estructuras visibles relevantes para la clase; para moluscos, valvas y elementos diagnósticos que el especialista indique.
4. **Aletas/cola o estructuras equivalentes:** toma cercana enfocada y una toma de contexto.
5. **Variación real:** si es posible, repetir con condiciones distintas y registrar cada toma con el mismo ejemplar/sesión.

No forzar una vista que dañe o altere el ejemplar. El especialista debe definir caracteres diagnósticos y tomas específicas de cada taxón antes de la anotación final.

## Condiciones de imagen

- Preferir luz uniforme y difusa, sin reflejos que oculten escamas/valvas, sin sombras fuertes ni filtros de color.
- Usar fondo simple de contraste suficiente; incluir una escala física junto al ejemplar cuando sea seguro y no cubra caracteres.
- Enfocar el ejemplar, evitar movimiento y mantener resolución suficiente. Capturar el ejemplar completo y luego los detalles.
- Registrar `angle` como `lateral`, `dorsal`, `head_detail`, `fin_detail` o `other`; `lighting` como `diffuse`, `mixed`, `low` o `glare`; `image_quality` como `pending`, `evaluable` o `noevaluable` con causa.
- Guardar el original sin edición. Las copias derivadas deben mantener referencia al archivo original y transformaciones aplicadas.

## Identificadores y metadatos

Formato de identificadores recomendado: `IMG-<uuid>`, `SP-<uuid>` y `SES-<uuid>`. No codificar especie, puerto ni nombre de persona en identificadores. La columna `file_path` es relativa a `data/raw/images/` (por ejemplo, `IMG-<uuid>.jpg`). Completar las columnas definidas en `data/raw/images/metadata.csv`; conservar licencia/consentimiento de cada archivo. Registrar fabricante/modelo de cámara en un campo adicional solo si se necesita para el estudio.

## EXIF y privacidad

Preservar EXIF del original solo cuando exista autorización y sea útil para el estudio. Revisar y retirar GPS, nombre de autor u otros metadatos personales antes de compartir derivados. Nunca asumir que la fecha EXIF sustituye `capture_date` documentada.

## Rechazo y revisión

Marcar `noevaluable` si la imagen está corrupta, desenfocada, sobreexpuesta, subexpuesta, obstruida, recortada de forma crítica, contiene varias especies sin ejemplar objetivo distinguible o carece de caracteres suficientes. No borrar automáticamente: conservar el archivo original bajo control de acceso y registrar causa. Casos taxonómicamente ambiguos pasan a revisión humana.

## Consentimiento

Usar `docs/consentimiento_captura.md`. No recolectar ni publicar hasta que la persona responsable haya leído, aceptado y firmado el formulario aplicable y se hayan comprobado requisitos institucionales. El archivo de consentimiento firmado se guarda fuera del repositorio público; `consent_status` registra solo el estado y una referencia interna no identificable.
