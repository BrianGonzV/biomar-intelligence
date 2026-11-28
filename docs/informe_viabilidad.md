# Informe de viabilidad de datos tabulares (E1-P1-02)

Responsable: Brian (Integrante 1). Fuente analizada: archivo de datos abiertos de la Dirección
Regional de la Producción de Piura (DIREPRO), volumen de desembarque de recursos
hidrobiológicos, corte 07-2026. Las tablas salen del script `src/data/viabilidad.py`
(no se escribieron a mano) y están en `docs/tabla_viabilidad_*.csv`.

## 1. Cómo es el archivo
- 4 703 filas, de enero de 2022 a julio de 2026: 55 meses. De ellas, 4 653 tienen especie y 50 no (ver la duda más abajo).
- 15 puntos de desembarque de Piura (10 públicos y 5 privados anónimos: PDP Privado 1 a 5).
- 169 especies (172 nombres escritos distinto, unidos al pasar a mayúsculas).
- Unidad: toneladas métricas brutas. 50 filas no tienen especie ni volumen y 1 fila con especie tiene el volumen vacío. No hay ceros ni negativos.
- No trae mes y año por separado: solo `FECHA_CORTE` (por ejemplo 20260731). Se tomó como el
  mes al que corresponde el volumen. **Falta confirmarlo con el diccionario de la ficha del dataset.**
- Hay 169 filas donde el número usa coma de miles sin comillas (por ejemplo `3,027.378`),
  lo que rompe la lectura normal del CSV. La ingesta lo corrige y se comprobó que las
  toneladas totales coinciden antes y después (652 619.6 t).
- Todo es de Piura. No hay datos de La Libertad ni de Áncash en este archivo.
- Un mes que no aparece no significa cero: no sabemos si no hubo pesca o no se registró.
  En la prueba se trata como mes sin dato.

## 2. Resultado de la prueba (mínimo: 36 meses seguidos)

Se probó a tres niveles:

| Nivel | Series | Cumplen 36 meses seguidos |
|---|---|---|
| A. Punto de desembarque × especie | 418 | 13 |
| B. Especie (suma de todo Piura) | 169 | 16 |
| C. Punto de desembarque (todas las especies) | 15 | 8 |

### Nivel B: especies que cumplen
| Especie | Meses con dato | Huecos | Racha continua | Total (t) |
|---|---|---|---|---|
| POTA | 55 | 0 | 55 | 406,023 |
| CONCHA DE ABANICO | 55 | 0 | 55 | 85,043 |
| MERLUZA | 55 | 0 | 55 | 10,274 |
| FALSO VOLADOR | 54 | 1 | 51 | 7,483 |
| TIBURON ZORRO | 55 | 0 | 55 | 2,047 |
| CABRILLA | 55 | 0 | 55 | 1,857 |
| LISA | 55 | 0 | 55 | 1,382 |
| MOBULA RAYA | 55 | 0 | 55 | 1,314 |
| CHIRI LOMO NEGRO | 51 | 4 | 40 | 1,290 |
| ATUN | 48 | 3 | 40 | 1,106 |
| TIBURON AZUL | 55 | 0 | 55 | 906 |
| CACHEMA | 55 | 0 | 55 | 795 |
| CAGALO | 55 | 0 | 55 | 632 |
| SIERRA | 48 | 7 | 40 | 245 |
| CONGRIO | 55 | 0 | 55 | 157 |
| TIBURON DIAMANTE | 55 | 0 | 55 | 155 |

### Nivel C: puntos de desembarque
| Punto de desembarque | Meses con dato | Huecos | Racha continua | Total (t) |
|---|---|---|---|---|
| PDP PRIVADO 3 | 55 | 0 | 55 | 174,876 |
| PDP PRIVADO 4 | 39 | 16 | 31 | 105,343 |
| PDP PRIVADO 2 | 55 | 0 | 55 | 96,355 |
| DPA PARACHIQUE | 55 | 0 | 55 | 90,591 |
| DPA YACILA | 31 | 0 | 31 | 36,574 |
| PDP PRIVADO 1 | 46 | 9 | 22 | 33,875 |
| TPZ PARACHIQUE | 35 | 0 | 35 | 25,770 |
| PDP PRIVADO 5 | 9 | 0 | 9 | 23,668 |
| DPA TALARA | 55 | 0 | 55 | 22,320 |
| DPA PAITA | 35 | 0 | 35 | 20,660 |
| DPA MANCORA | 55 | 0 | 55 | 11,104 |
| DPA LOS ORGANOS | 55 | 0 | 55 | 6,096 |
| DPA EL NURO | 55 | 0 | 55 | 4,412 |
| DPA LAS DELICIAS | 52 | 1 | 40 | 905 |
| DPA LOBITOS | 22 | 0 | 22 | 71 |

### Nivel A: las 13 series punto × especie que cumplen
| Punto de desembarque | Especie | Meses con dato | Racha continua | Total (t) |
|---|---|---|---|---|
| DPA PARACHIQUE | CONCHA DE ABANICO | 55 | 55 | 71,580 |
| PDP PRIVADO 2 | FALSO VOLADOR | 53 | 50 | 5,965 |
| DPA LOS ORGANOS | MERLUZA | 55 | 55 | 4,760 |
| DPA MANCORA | TIBURON ZORRO | 55 | 55 | 1,698 |
| DPA TALARA | CABRILLA | 54 | 48 | 1,613 |
| DPA MANCORA | CHIRI LOMO NEGRO | 50 | 40 | 719 |
| DPA MANCORA | MOBULA RAYA | 54 | 38 | 690 |
| DPA MANCORA | TIBURON AZUL | 55 | 55 | 654 |
| DPA LAS DELICIAS | CACHEMA | 52 | 40 | 463 |
| DPA MANCORA | SIERRA | 48 | 40 | 96 |
| DPA MANCORA | CACHEMA | 53 | 38 | 88 |
| DPA MANCORA | TIBURON DIAMANTE | 55 | 55 | 76 |
| DPA MANCORA | CONGRIO | 54 | 52 | 43 |

### Duda: los 50 puntos-mes sin especie
Hay 50 filas donde un punto de desembarque aparece en un mes sin especie y sin volumen
(PDP Privado 4: 16, DPA Paita: 13, DPA Lobitos: 9, PDP Privado 1: 6, PDP Privado 5: 3,
DPA Las Delicias: 2, TPZ Parachique: 1). En esos meses el punto no tiene ninguna otra fila.
No sabemos si significa "no hubo desembarque" (cero) o "no se informó".

- En la ingesta esas filas quedan fuera de la tabla principal y se guardan en
  `data/processed/puntos_mes_sin_especie.csv`.
- Las tablas de arriba las tratan como mes sin dato.
- Si significaran "sin desembarque", el nivel C cambiaría: 12 de los 15 puntos tendrían 36 o más
  meses seguidos (se sumarían PDP Privado 4 con 55, DPA Paita, PDP Privado 1 y TPZ Parachique con 36).
- Hay que confirmarlo en la ficha del dataset o preguntando a la DIREPRO. Hasta entonces la
  decisión de abajo se apoya en la lectura más prudente (mes sin dato).

## 3. Las especies candidatas del plan

A nivel de toda Piura:

| Especie | Meses con dato | Huecos | Racha continua | Total (t) |
|---|---|---|---|---|
| POTA | 55 | 0 | 55 | 406,023 |
| ANCHOVETA | 45 | 8 | 22 | 84,648 |
| BONITO | 50 | 5 | 15 | 16,820 |
| CABALLA | 37 | 18 | 7 | 4,862 |
| JUREL | 15 | 35 | 3 | 229 |

Mejor punto de desembarque para cada una (nivel A):

| Especie | Punto de desembarque | Racha continua | Meses con dato | Total (t) |
|---|---|---|---|---|
| ANCHOVETA | PDP PRIVADO 4 | 22 | 36 | 69,584 |
| BONITO | PDP PRIVADO 4 | 10 | 29 | 6,643 |
| CABALLA | PDP PRIVADO 4 | 7 | 12 | 1,201 |
| JUREL | DPA TALARA | 3 | 4 | 64 |
| POTA | DPA PAITA | 34 | 34 | 15,614 |

Lo que se ve:
- Solo la **pota** tiene serie completa (55 meses) y es además la de mayor volumen, pero solo
  sumando todos los puntos. En cada punto por separado no llega a 36 meses seguidos.
- **Jurel, caballa, bonito y anchoveta** no sirven con este archivo: casi no aparecen
  o aparecen en pocos meses sueltos.
- Hay series largas de otras especies (concha de abanico, merluza, falso volador, cabrilla,
  cachema, lisa, tiburón zorro...), pero varias son de muy pocas toneladas.

## 4. Decisión (propuesta, hay que confirmarla con el equipo y el especialista)

**Acotar el alcance.** Con esta fuente no se cumple el plan original de puerto × especie para
las especies que se habían pensado. Lo que sí se puede hacer:

1. Modelar **por especie a nivel de la región Piura** (nivel B), empezando por pota y
   concha de abanico, y sumando las que cumplan 36 meses y tengan volumen razonable.
2. Opcionalmente, modelar el **total por punto de desembarque** (nivel C) en los 8 puntos que cumplen.
3. Las especies del piloto de visión deben coincidir con las del modelo de datos. Esto hay que
   hablarlo con el Integrante 2 y el especialista, porque hoy las candidatas de fotos
   (jurel, caballa, bonito) no tienen serie suficiente. Alternativa: buscar otra fuente
   (tablero de PRODUCE o anuarios) para esas especies.

Siguiente paso: llevar esta tabla a la reunión del equipo y cerrar especies y nivel de
agregación antes del Gate 1. Si no se encuentra una fuente mejor, esta decisión queda como el
plan B del riesgo 1.

Fecha: ____
