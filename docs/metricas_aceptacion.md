# Costo de error y métricas de aceptación (parte ML) (E1-P1-10)

Estado: borrador. La meta numérica se fija cuando exista el baseline (Etapa 2).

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
- Error por especie, por puerto y por mes.
- Cobertura de los intervalos de predicción (80 % y 90 %) frente a la cobertura nominal.

## Qué se compara
El baseline es el promedio estacional por especie y puerto calculado solo con datos de
entrenamiento. El test son los últimos 6 a 12 meses y se usa una sola vez al final.

## Criterio de aceptación
El modelo candidato debe tener menor MAE que el baseline en el test y los intervalos deben
cubrir cerca de lo prometido. El porcentaje exacto de mejora: ____ (se define al ver el
baseline y se justifica aquí). Si no mejora al baseline, se reporta tal cual.
