# Costo de error y métricas de aceptación (parte ML) (E1-P1-10)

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
