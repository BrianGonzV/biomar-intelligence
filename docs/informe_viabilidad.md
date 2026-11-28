# Informe de viabilidad de datos tabulares (E1-P1-02)

Estado: **borrador, falta correr el notebook con el archivo real**.

## 1. Qué se revisó
Se buscaron series mensuales de desembarque por puerto y especie. El detalle de cada
fuente está en `docs/inventario_datos_tabulares.md`.

## 2. Qué se encontró hasta ahora (sin descargar todavía)
- Hay un conjunto abierto del Gobierno Regional de Piura con desembarque mensual por
  puerto y por especie en TMB. Falta abrirlo y contar los meses reales.
- PRODUCE tiene un tablero y anuarios con puertos y especies, pero hay que ver si el
  detalle es mensual y si se puede descargar sin pasar por PDF.
- Para Salaverry/Malabrigo no encontré todavía un archivo abierto mensual por especie.

## 3. Resultado de la prueba (completar con `notebooks/00_viabilidad.ipynb`)
Pegar aquí `docs/tabla_viabilidad.csv` como tabla.

| Puerto | Especie | Desde | Hasta | Meses con dato | Huecos | Racha continua | ¿≥36 continuos? |
|--------|---------|-------|-------|----------------|--------|----------------|-----------------|
|        |         |       |       |                |        |                |                 |

Otras preguntas a responder:
- ¿El archivo trae esfuerzo de pesca (viajes, embarcaciones)? Sí / No
- ¿Hay meses con cero o sin valor? ¿Cuántos?
- ¿Qué puertos y especies del plan no tienen datos?

## 4. Decisión
Marcar una y justificar en 3 o 4 líneas:
- [ ] Seguimos con el alcance del plan (puertos y especies con ≥36 meses continuos).
- [ ] Acotamos el alcance (menos puertos, o agrupar por macrozona, o cambiar a otros
      puertos como los de Piura).
- [ ] No hay datos suficientes: usar una sola serie con historial suficiente y declarar la limitación.

Fecha y responsable: Brian (Integrante 1), fecha: ____
