# Manual de usuario — BioMar Intelligence

**Estado:** guía del prototipo local. Las predicciones y reportes son
experimentales; este manual no acredita aprobación del Gate 3 ni de la Etapa 4.

## Iniciar

Desde la raíz del repositorio:

```powershell
uv sync --locked
uv run streamlit run app.py --server.address 127.0.0.1
```

La app usa artefactos locales. En un clon nuevo pueden faltar imágenes,
agregados, checkpoint u otros archivos grandes: su recuperación DVC se deja
pendiente y no se debe interpretar el estado vacío como ausencia de datos en el
proyecto original.

## Vistas principales

- **Desembarques:** observaciones mensuales y resúmenes para los filtros.
- **Pronóstico:** estimación regional experimental, baseline e intervalos.
- **Laboratorio ML:** métricas del test y limitaciones del modelo.
- **Mapa:** marcadores, animación mensual, columnas 3D y resumen regional. Los
  filtros de puerto, especie y periodo se comparten con otras vistas. Los
  puertos sin coordenadas permanecen en la tabla; no se les asigna ubicación.
- **Visión:** acepta JPG/JPEG, PNG y WebP hasta 20 MB. Propone una de cuatro
  especies o se abstiene. `NO_IDENTIFICABLE` es abstención, no una clase
  entrenada ni detección OOD validada. Consulta la confianza, las alternativas y
  Grad-CAM como apoyo, nunca como confirmación taxonómica.
- **Agente integrado:** permite foto opcional, especie manual, puerto y mes.
  Ejecuta herramientas locales y detiene el flujo para revisión humana. La
  persona puede aprobar, corregir especie o rechazar; una corrección vuelve a
  ejecutar cálculos. No confundas una prueba automática de esa pausa con una
  aprobación real de usuario.
- **Asistente:** en modo demo offline muestra pasajes recuperados, no redacta
  una respuesta LLM. Si no hay proveedor configurado, muestra los pasajes y
  avisa que no generó respuesta. No uses el texto recuperado como norma vigente.
- **Límites y ética:** alcance y advertencias del prototipo.

## Interpretar resultados

La clasificación visual alcanzó macro-F1 0,824 en test (72 imágenes); el test
incluye solo cinco jureles y las etiquetas esperan revisión taxonómica
especializada. El pronóstico tabular es regional para Piura, no un pronóstico
del puerto. Lee los intervalos y advertencias junto con la predicción; no uses
el prototipo para cuotas, fiscalización, sanciones ni decisiones comerciales.

Las fuentes RAG pueden ser incompletas o no corresponder al taxón consultado.
Abre el documento y comprueba la página antes de repetir una afirmación. Sin
proveedor LLM, la app no genera una respuesta conversacional.

## Incidencias frecuentes

| Síntoma | Qué hacer |
|---|---|
| Una vista de datos aparece vacía | Comprueba que el agregado local existe y que cargó correctamente. |
| Visión muestra `modelo_no_cargado` | No hay predicción; no presentes una especie. El checkpoint no se descarga automáticamente. |
| Visión devuelve abstención | Solicita revisión experta; no fuerces una etiqueta. |
| RAG muestra solo pasajes | Es el comportamiento esperado sin proveedor LLM o en modo demo offline. |
| El agente solicita revisión | Lee incertidumbres, pronóstico y recuperación; si monitoreo indica que no hay toneladas observadas, no lo interpretes como cero. Registra la decisión real de la persona. |
| Un puerto no aparece geolocalizado | Consulta la tabla; no inventes coordenadas. |

Conserva trazas y capturas sin publicar fotos privadas ni credenciales. Para
metodología, configuración y limitaciones consulta [manual_tecnico.md](manual_tecnico.md)
y [estado del Gate 3](pruebas/gate_3_estado.md).
