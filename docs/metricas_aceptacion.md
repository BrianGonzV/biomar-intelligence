# Costo de error y métricas de aceptación (parte ML) (E1-P1-10)

## Visión artificial (Integrante 2)

Esta sección define cómo se medirá el clasificador visual. No establece resultados ni umbrales alcanzados: actualmente no hay fotografías anotadas ni modelo de visión en el repositorio. La clase taxonómica requiere validación externa y las métricas solo se calcularán sobre divisiones sin fuga por ejemplar y sesión.

- **Confusión entre especies:** riesgo de asignar nombre incorrecto a un ejemplar; revisar especialmente pares de clases visualmente parecidas con especialista.
- **Falso positivo de especie:** el sistema emite una especie no sustentada por la foto. Debe existir salida de rechazo y revisión humana.
- **Falso negativo/rechazo:** ejemplar de una clase soportada queda como `noevaluable` o `fuerade_catalogo`; reduce cobertura y debe analizarse por especie y condición.
- **Macro-F1:** promedio no ponderado del F1 por clase; evita que la clase más abundante oculte bajo desempeño en minorías.
- **Recall por especie:** proporción de ejemplos de una especie recuperados correctamente; se reporta por clase y con n de soporte.
- **Matriz de confusión:** conteos reales/predichos usando orden de clases explícito, incluyendo `NO_IDENTIFICABLE` si se entrenó y evaluó.
- **Calibración:** Temperature Scaling se ajusta con validación; ECE y diagrama de fiabilidad resumen diferencias entre confianza y acierto. No usar el test para fijar temperatura ni umbral.
- **Rechazo:** medir curva cobertura-riesgo según umbral de confianza, y presentar cobertura, error entre aceptados y n por umbral. El rechazo por score no demuestra detección de fuera de catálogo; requiere set externo de especies no incluidas.
- **Robustez:** estratificar métricas por ángulo, iluminación, calidad y, si es posible, sesión/procedencia; no interpretar estratos pequeños sin su soporte.

Las metas numéricas y el costo relativo de falsos positivos/falsos negativos deben acordarse con el usuario y especialista antes de evaluar. Hasta entonces se reportan métricas descriptivas sin declarar aceptación. Cualquier evaluación final requiere test independiente no usado para elegir arquitectura, temperatura ni umbral.

## Qué cuesta equivocarse
- **Subestimar** el desembarque: se puede preparar poco personal, transporte o frío, y
  el monitoreo parecería que hay menos pesca de la real.
- **Sobrestimar**: se pueden mover recursos que no se necesitan y dar una idea falsa de
  abundancia.
- En este proyecto el pronóstico solo apoya la lectura de tendencias; no decide
  sanciones ni cuotas, así que el costo es de planificación, no legal.
- Se podría decidir (con el especialista) si subestimar pesa más que sobrestimar. Si se
  decide que sí, se reportará también el error por separado para cada lado.

## Métricas
- MAE en toneladas (principal, fácil de explicar).
- RMSE (castiga más los errores grandes).
- Error por especie y mes en el piloto regional. La evaluación por puerto exige un modelo local y series con cobertura suficiente.
- Cobertura de los intervalos de predicción (80 % y 90 %) frente a la cobertura nominal.

## Qué se compara
El baseline usa el promedio mensual estacional por especie en Piura y el promedio por
especie como respaldo. Ambos se estimaron con enero 2022 a enero 2025. El test
comprende agosto 2025 a julio 2026 y se usó en la comparación final.

## Criterio de aceptación
El criterio original pide menor MAE frente al baseline en el test y cobertura cercana
a 80 % y 90 %. El equipo aún debe acordar con el especialista un umbral de mejora
operativamente relevante. La revisión de esta corrida exige evidencia de mejora
(IC pareado de ΔMAE con extremo superior bajo cero) y reporta toda diferencia de cobertura.

RF obtuvo un MAE 4,73 % menor en el test, con IC 95 % de ΔMAE de −565,73 a +250,44 TMB.
La cobertura fue 69,44 % y 77,78 %, con déficits de 10,56 y 12,22 puntos porcentuales.
La validación previa favoreció el baseline. Los resultados sustentan el uso experimental.
