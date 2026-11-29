# Filas para la matriz de antecedentes (para pasar al Integrante 3)

Separo lo que dicen los artículos ("encontrado") de lo que yo propongo para nuestro proyecto
("propuesto"). Fecha de consulta: 28/11/2026.

Las dos fichas verificadas están en [BibTeX para importar a Zotero](antecedentes_ml.bib).

## Antecedente 1: Yáñez et al. (2017)
- **Referencia (APA 7):** Yáñez, E., Plaza, F., Sánchez, F., Silva, C., Barbieri, M., & Bohm, G. (2017). Modelling climate change impacts on anchovy and sardine landings in northern Chile using ANNs. *Latin American Journal of Aquatic Research, 45*(4), 675-689. https://doi.org/10.3856/vol45-issue4-fulltext-4
- **Problema (encontrado):** predecir los desembarques mensuales de anchoveta y sardina en el norte de Chile y ver cómo cambiarían con el cambio climático.
- **Datos (encontrado):** desembarques, esfuerzo de pesca y doce variables ambientales, de 1980 a 2012.
- **Modelo (encontrado):** redes neuronales artificiales; luego se simplificaron usando solo el esfuerzo de pesca y la temperatura superficial del mar.
- **Evaluación (encontrado):** validación externa con R² de 95 % para anchoveta y 99 % para sardina; los modelos simplificados mantuvieron un ajuste muy parecido.
- **Limitación (propuesto):** usa esfuerzo de pesca, que en nuestros datos no tenemos; es del norte de Chile y no de Piura.
- **Oportunidad (propuesto):** apoya usar la temperatura del mar como variable exógena y probar modelos simples; nosotros usaremos árboles (Random Forest y Gradient Boosting) y daremos intervalos de incertidumbre.

## Antecedente 2: Tomalá-Solano et al. (2025)
- **Referencia (APA 7):** Tomalá-Solano, D., Montalvo-Márquez, F. J., & Revelo-Salgado, G. (2025). Proyección del precio de la harina de pescado mediante modelos ARIMA basados en la temperatura superficial del mar y la producción de *Engraulis ringens*. *Agroindustrial Science, 15*(3), 313-322. https://doi.org/10.17268/agroind.sci.2025.03.12
- **Problema (encontrado):** relacionar la temperatura superficial del mar con los desembarques de anchoveta y proyectar el precio de la harina de pescado.
- **Datos (encontrado):** series anuales de temperatura (zona Niño 1+2), desembarques de anchoveta del norte y centro del Perú (IMARPE) y precio de la harina (BCRP), de 1980 a 2015.
- **Modelo (encontrado):** ARIMA con la metodología Box-Jenkins.
- **Evaluación (encontrado):** correlación entre temperatura y precio de r = 0,533 (p = 0,0004); los modelos funcionan mejor a corto plazo, hasta unos tres años.
- **Limitación (encontrado):** usan datos anuales y sin componente estacional; los autores proponen pasar a datos mensuales con estacionalidad.
- **Oportunidad (propuesto):** nuestro proyecto trabaja con datos mensuales, estacionalidad y variables ambientales, que es el paso siguiente que ese artículo propone.
