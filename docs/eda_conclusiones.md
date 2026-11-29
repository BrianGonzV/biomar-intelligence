# Conclusiones del EDA (E1-P1-06)

Cifras descriptivas del archivo de Piura (4 653 filas, enero 2022 a julio 2026).
El [notebook](../notebooks/01_eda.ipynb) genera las figuras de cobertura, volumen,
estacionalidad y tendencia. La comparación ambiental se limitó a entrenamiento.

## 1. Qué pesa más
- La pota es el 62 % de las toneladas del archivo. Le siguen concha de abanico (13 %) y anchoveta (13 %). Bonito es 2,6 %.
- Por eso el total de Piura se mueve casi igual que la pota.
- Por punto de desembarque, cuatro puntos reúnen el 72 %: PDP Privado 3 (27 %), PDP Privado 4 (16 %), PDP Privado 2 (15 %) y DPA Parachique (14 %). Tres de esos cuatro son privados anónimos, así que no se podrán ubicar en un mapa.

## 2. Tendencia
- El total mensual de Piura tiene un promedio de 11 900 t. El mes más bajo fue julio de 2025 (3 500 t) y el más alto abril de 2026 (32 400 t).
- Por años completos: 2022: 136 900 t; 2023: 114 100 t; 2024: 112 700 t; 2025: 158 600 t. No hay una tendencia clara.
- 2026 llega hasta julio con 130 300 t. En los mismos meses (enero a julio) de 2025 hubo 81 300 t, es decir un 60 % más. El salto viene de la pota (99 000 t frente a 48 100 t).

## 3. Estacionalidad
- En el total de Piura, los meses más altos en promedio son junio, abril y enero, y los más bajos agosto, noviembre y diciembre. Pero la variación entre años es grande (en octubre, por ejemplo, el coeficiente de variación llega a 0,93), así que el patrón estacional del total no es muy firme.
- Por especie se ve más claro: la concha de abanico sube de septiembre a enero y es baja de abril a junio; la anchoveta es más alta de enero a marzo; el bonito, en enero y febrero; la pota, de abril a junio.
- La autocorrelación de la pota es de 0,52 con un mes de rezago y casi cero (0,05) con 12 meses: depende de lo que pasó en los meses anteriores, no del mismo mes del año anterior. En la concha de abanico es de 0,79 con un mes y 0,36 con 12 meses, algo más estacional.
- Para el modelo esto sugiere usar rezagos de 1 a 3 meses, y que un baseline puramente estacional va a ser débil para la pota.

## 4. Huecos y valores raros
- La pota casi desaparece de agosto a diciembre de 2024 (0,2 t en noviembre). Hay que revisar si fue un evento real o un problema de registro.
- Valores atípicos (más de 3 desviaciones): pota en abril de 2026 (28 900 t), concha de abanico en enero de 2026 (7 000 t), anchoveta en enero de 2022 (9 900 t) y bonito en febrero de 2022 y enero de 2025. Parecen picos reales; no se deben borrar sin revisarlos.
- Anchoveta tiene dato en 45 de los 55 meses y bonito en 50.
- Dato de la fuente a corregir: PDP Privado 4 aparece 3 veces (abril de 2026) con ubigeo 200501 (que es de Paita) aunque su provincia y distrito son Sechura; el resto de sus filas usan 200801.

## 5. Pilotaje y ambiente

El piloto usa pota, concha de abanico y merluza. Las tres series tienen 55 meses
regionales consecutivos. El STL de pota usa el periodo mensual 12 sobre la serie
completa observada. Las correlaciones lineales entre volumen y anomalía Niño 1+2
de dos meses antes fueron 0,042 para pota, −0,373 para concha de abanico y −0,401
para merluza, con 37 pares por especie. Describen asociación bajo el corte disponible.
[NOAA/CPC](https://www.cpc.ncep.noaa.gov/data/indices/index.shtml)
