# Póster y abstract · Datos y ML (E4-P1-10)

## Texto para el póster

**Pregunta.** ¿Se puede estimar el desembarque mensual de especies del piloto en Piura
y comunicar la incertidumbre de esas estimaciones?

**Método.** 55 meses de DIREPRO Piura. Pota, concha de abanico y merluza.
Validación temporal expansiva, baseline estacional, Random Forest y Gradient Boosting.

**Resultado.** MAE de test 3.698 TMB para RF frente a 3.882 TMB para el baseline.
La diferencia tiene un intervalo que incluye cero. Las bandas nominales 80 % y 90 %
cubrieron el 69,4 % y el 77,8 %.

**Mapa.** Nueve puntos referenciales sobre el límite departamental de Piura. Los
puntos sin coordenadas verificadas figuran en la tabla. [Mapa a 300 dpi](figuras/mapa_piura.png)

## Abstract

Los desembarques pesqueros en Piura presentan variaciones estacionales y episodios de
alto volumen que dificultan la planificación del monitoreo. BioMar Intelligence evaluó
un piloto de pronóstico mensual regional para pota, concha de abanico y merluza con datos
de DIREPRO Piura de enero de 2022 a julio de 2026. Se comparó un promedio estacional
por especie con Random Forest y Gradient Boosting. Los modelos incorporaron desembarques
previos, estacionalidad y la anomalía rezagada Niño 1+2. Los hiperparámetros se eligieron
con ventanas temporales expansivas dentro del entrenamiento y se reservaron doce meses
para la prueba final. Random Forest obtuvo un error absoluto medio de 3.698 toneladas
métricas brutas, frente a 3.882 del promedio estacional. El intervalo de confianza
pareado de la diferencia incluyó cero. Las bandas nominales del 80 % y 90 % cubrieron
el 69,4 % y el 77,8 % de las observaciones, respectivamente. Los errores más altos
correspondieron a meses de desembarque elevado de pota. Los tableros permiten consultar
valores observados por puerto y comparar proyecciones regionales con su referencia
histórica. El piloto documenta la incertidumbre y los errores extremos para su uso
exploratorio en monitoreo pesquero.
