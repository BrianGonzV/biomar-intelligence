# Guía de integración · Integrante 1

El punto de partida para el equipo es `main`. El [README](../README.md) explica
cómo recuperar el corte DVC, ejecutar las pruebas y abrir la aplicación.

| Integrante | Archivos que recibe | Comprobación pendiente |
|---|---|---|
| 2 · Visión y mapas | [Puntos y límites](../data/geo/), [fuentes geoespaciales](capa_geoespacial_piura.md), [mapa a 300 dpi](figuras/mapa_piura.png) | Revisar el mapa en la app final. Compartir el JSON de evaluación de Visión y firmar el [cotejo de cifras](auditoria_cifras_ml.md). |
| 3 · RAG y antecedentes | [BibTeX](antecedentes_ml.bib), [matriz](matriz_filas_integrante1.md), [traza y fuentes del Escenario 2](pruebas/escenario_2.md) | Importar las referencias a Zotero y comprobar la recuperación de una fuente oficial en el flujo integrado. |
| 4 · Plataforma y UX | [Aplicación](../app.py), [tableros y filtros](../src/ui/dashboard_ml.py), [contratos Pydantic](manual_tecnico.md#contratos-de-integración) | Conectar los filtros y registrar captura, traza y latencia en la aplicación del equipo. |

Para la prueba conjunta, usa **DPA Paita · POTA · 2025-10**. Verifica que la app
identifique la estimación y su intervalo como regionales, muestre Paita como
referencia histórica y exhiba la advertencia por intervalo amplio. El corte
publicado conserva los resultados de test y el modelo experimental.

Al terminar la integración, el equipo debe registrar la [sesión con usuarios y SUS](prueba_usuarios.md)
y el [ensayo oral](ensayo_sustentacion_ml.md). El [texto de póster y el abstract](poster_abstract_ml.md)
están disponibles para el material conjunto.
