# Protocolos de organización comparados con Huánuco

La extensión busca dos bloques con tres roles ordenados. En QU1001 ambos empiezan en 800 y terminan en 500, con un intermedio distinto, de 700 y 580. El experimento localiza correspondencias en el corpus, conserva las cuerdas que las sustentan y enfrenta las mismas reglas de búsqueda a secuencias simuladas. El ranking principal sigue disponible en Genome Engine. [Ficha oficial de Huánuco](https://hackatonquipu.com/bases#ficha-huanuco).

## Reproducción

Ejecuta `python -m huaranga.run`, `python -m huaranga.reverse` y `python -m huaranga.protocol`, en ese orden si todavía no tienes los resultados. La tercera orden fija la semilla 20261128 y usa 999 réplicas por modelo nulo. Comprueba que el ranking y la prueba de expresiones provienen del mismo SQLite. Abre `results/genome/protocolo/index.html` para inspeccionar el sexto puesto, la evidencia de los candidatos y los casos exactos. El JSON registra las distribuciones nulas y los identificadores originales de cada cuerda utilizada.

## Qué se reconstruye

Los seis componentes de referencia se extraen de la asignación oficial. El bloque estatal usa 1–2, 3–6 y 25. El local usa 7–12, 13–21 y 26. Las colgantes 22–24 y las subsidiarias quedan fuera de las sumas. Los bloques observados totalizan 2.000 y 1.880. Los 4.000 corresponden a la referencia administrativa. [Asignaciones, referencia e intervalo excluido](https://hackatonquipu.com/bases#ficha-huanuco).

La representación registra cada grupo físico contiguo de nivel 1, sus colgantes, sus posiciones y su suma cuando todos los valores están disponibles. También conserva los identificadores de padre en las cuerdas y la referencia de origen a la ficha. `A` y `B` son etiquetas de comparación. Las correspondencias con los bloques de QU1001 se eligen por similitud de proporciones bajo las dos asignaciones posibles. Los roles inicio, intermedio y cierre describen una construcción matemática. El color y la lectura histórica quedan fuera de la puntuación.

La gramática admite tres órdenes físicos, con cierres al final, bloques en serie o alternancia por rol. La búsqueda enumera seis grupos distintos con hasta dos grupos omitidos entre ellos. Cada grupo utilizado tiene identificador y suma positiva observada. Al menos tres de los cuatro inicios e intermedios tienen varias cuerdas. Los cierres pueden ser de una a tres cuerdas. La pauta estricta pide cuatro grupos de varias cuerdas, cierres de una cuerda, descensos estrictos dentro de ambos bloques, igualdad de los dos inicios y cierres y diferencia de los intermedios. La puntuación flexible puede priorizar paralelos parciales aunque una comprobación del patrón estricto falle.

| Dimensión | Peso de la búsqueda principal |
| --- | ---: |
| Proporciones de los seis componentes, bajo una escala común | 35 % |
| Igualdad exacta y proximidad relativa de las dos anclas | 30 % |
| Cuatro comparaciones descendentes dentro de los bloques | 20 % |
| Forma de grupo múltiple o de una cuerda según su papel | 15 % |

Cada grupo omitido resta 0,025. Usar una disposición distinta de QU1001 resta otros 0,025. Este costo fijo limita explicaciones que requieren saltos o reordenamientos. Las pruebas de sensibilidad quitan las anclas, aumentan su peso, retiran la penalización y la duplican. Los métodos de referencia solo puntúan las proporciones o la forma física con el mismo conjunto de alternativas admisibles. El visor distingue la ventana ganadora de las coincidencias estrictas y enumera las asignaciones que quedan fuera.

## Qué sostiene el contraste

- **Mismo tamaño.** Permuta sumas de grupos completos de igual número de cuerdas manteniendo las posiciones, los tamaños, la máscara de datos disponibles y el patrón físico. Este nulo conserva los paquetes internos, pero puede romper su orden serial entre grupos. En una ficha con sumas homogéneas por tamaño hay pocos intercambios efectivos.
- **Paquetes de tres y seis.** Divide cada secuencia en paquetes de grupos vecinos con fase inicial aleatoria y permuta el orden de los paquetes. Conserva el orden dentro de cada paquete y mueve grupos completos con sus tamaños y máscara de cobertura. El nulo de seis conserva tramos más largos. Los dos permiten cambios en las fronteras entre paquetes.
- **Selección y multiplicidad.** Cada réplica repite la misma búsqueda y el mejor puntaje por familia, incluso si una ficha sin ventanas en el orden observado se vuelve evaluable al reordenarla. El contraste principal es la quinta puntuación familiar. Se calcula también el quinto puesto de la referencia de proporciones y el número de familias con alguna coincidencia exacta. Se aplica Holm a los nueve contrastes. El máximo simulado se informa por ficha bajo el nulo conjunto. Los pesos alternativos y la exclusión de Inkawasi y Puruchuco son análisis descriptivos de sensibilidad. Los vínculos familiares conocidos se reutilizan de Genome Engine y las dependencias arqueológicas desconocidas quedan abiertas. [Supuestos de las pruebas con máximos bajo permutación](https://pmc.ncbi.nlm.nih.gov/articles/PMC3873102/).
- **Controles.** La ficha oficial y su versión multiplicada por tres preservan el ajuste y la coincidencia estricta. Invertir el orden o sustituir los subtotales por cantidades planas elimina el motivo. También se prueba una variante con intermedios iguales. La similitud continua y la coincidencia exacta son criterios distintos.

## Resultado sobre el corpus

De las 588 fichas con cuerdas, **69 quipus de 61 familias** aportaron **5.924 alineamientos evaluables**. En 424 fichas faltaron seis grupos con suma positiva observada, en 52 falló el filtro de tamaños y en 43 faltó una ventana admisible en el orden original. Las 17 entradas del inventario sin cuerdas tampoco entraron. Las réplicas de paquetes pudieron producir ventanas en fichas que carecían de ellas en el orden observado.

| Nulo con 999 réplicas | p del quinto puesto, protocolo | p del quinto puesto, proporciones | p de familias con patrón exacto |
| --- | ---: | ---: | ---: |
| Sumas entre grupos del mismo tamaño | 0,454 | 0,079 | 0,205 |
| Paquetes de tres grupos vecinos | 0,341 | 0,055 | 0,112 |
| Paquetes de seis grupos vecinos | 0,476 | 0,130 | 0,311 |

Después de Holm, el quinto puesto del protocolo obtiene **p ajustado = 1,000** en los tres nulos. Para la búsqueda por proporciones, el menor p ajustado es **0,495**. Para el patrón exacto, el menor es **0,784**. Al excluir Inkawasi y Puruchuco, el p exploratorio del protocolo va de **0,349 a 0,468**. El experimento conserva el ranking principal porque el nuevo puntaje no ofrece una justificación más sólida.

Los cinco primeros del experimento son QU0168, QU0098, QU0212, QU0488 y QU0153. Tres piezas coinciden con el top 5 principal. Los baselines de proporciones y forma comparten una pieza cada uno con el top experimental. Quitar las anclas deja una coincidencia de cinco. Reforzarlas deja tres. Quitar la penalización deja tres y duplicarla deja cuatro. El quinto, QU0153, supera al sexto, QU0567, por **0,000059**. QU0567 mejora el orden por 0,25, que aporta 0,05 al puntaje, y recibe exactamente 0,05 más de penalización. Las proporciones deciden el corte.

En una prueba de sensibilidad a faltantes se ocultó por turno cada uno de los seis grupos utilizados y se volvió a buscar en toda la ficha. QU0153 alcanza el puntaje original del sexto en **0 de 6** ocultamientos. QU0567 lo conserva en **2 de 6**. Las demás fichas y el umbral se mantienen fijos durante esta prueba descriptiva.

La réplica y su versión a escala ×3 obtienen **0,975**. El control con intermedios idénticos obtiene **0,966** y el control plano **0,768**. Ninguno de esos dos controles negativos reproduce el patrón estricto. Un buen puntaje flexible puede reflejar propiedades compartidas y aun así dejar sin explicar una condición del protocolo.

## Síntesis de expresiones frente a detección aritmética

El visor reutiliza las predicciones retenidas de Reverse Engineering Engine. MDL y el detector aritmético simple seleccionaron la misma diferencia sin guarda en las tres pruebas. Tuvieron las mismas pérdidas y los mismos aciertos, **15/29** en QU0491 retenido, **6/15** en la mitad final de QU0491 y **1/57** fuera de Inkawasi. El único acierto externo vino de la frecuencia de respaldo. La comparación muestra el valor de una prueba con datos ocultos. Esta ejecución no aporta evidencia de una ventaja predictiva de la síntesis o de MDL frente a enumerar el detector aritmético simple.

## Caso arqueológico y límites de interpretación

QU0212 · KH0218 ofrece dos ventanas exactas bajo las restricciones. Comparten las anclas de 602 y 2. Una ventana asigna `602, 102, 2` y `602, 4, 2`. La otra cambia únicamente el grupo que aporta 4. Los inicios se apoyan en 13–14 y 17–18. Los cierres se apoyan en 23 y 31. Los cierres representan aproximadamente **0,28 %** y **0,33 %** de sus bloques, frente a **25,00 %** y **26,60 %** en Huánuco.

Los Ascher documentaron que la segunda parte de KH0218 contiene 19 colgantes de valor 2. Las dos cuerdas seleccionadas como cierres pertenecen a esa serie. La pauta local explica una vía concreta por la que se puede obtener un parecido exacto en el patrón de igualdades, aunque cambie el papel relativo de los subtotales. Las dos ventanas aportan una sola ficha y utilizan cuatro anclas comunes. [Ficha de KH0218 y notas de los Ascher](https://www.khipufieldguide.com/catalog/KH0218.html).

## Síntesis para especialistas

- **Observación.** Huánuco comparte dos anclas entre sus bloques oficiales. El corpus ofrece dos ventanas que reproducen la relación exacta en KH0218. Ambas reutilizan las mismas anclas y sus cierres caen dentro de una serie homogénea descrita en el catálogo.
- **Inferencia.** Una gramática compacta permite alinear esos grupos y reproducir la búsqueda bajo nulos que conservan agrupación y orden local. El patrón exacto y el ranking del protocolo quedaron por encima del umbral ajustado del 5 %. La correspondencia de KH0218 admite una explicación por la estructura serial ya documentada.
- **Incógnitas.** La función de cada grupo, el significado de los valores y la pertenencia a un género administrativo común requieren evidencia independiente. La contribución defendible es un método que vuelve verificable la analogía y muestra en qué condiciones pierde fuerza.
