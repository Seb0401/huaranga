# Reconstruir reglas aritméticas a partir de las cuerdas

Una sola regla, `cuerda 2 = cuerda 1 − cuerda 3`, recuperó **15 de 29 valores ocultos de QU0491** tras aprender en otras piezas de Inkawasi. La adaptación del detector de constante fija a la misma prueba recuperó 0 de 29. Fuera del archivo, la regla acertó 0 de 32 veces que pudo aplicarse. La evidencia apoya investigar una relación local y rechazar su uso como predictor general en este ensayo.

## Reproducción

Ejecuta primero `python -m huaranga.run --db data/quipus.sqlite` para generar el ranking. Después ejecuta `python -m huaranga.reverse` y abre `results/genome/reverse/index.html`. El prototipo usa 4.999 réplicas por nulo, semilla 20261128 y verifica que el ranking y el corpus tienen el mismo SHA-256 de origen. Los resultados se guardan en un directorio local excluido de Git.

La vista de QU0491 enlaza a la ficha original del Khipu Field Guide y muestra el esquema posicional, las alternativas de pseudocódigo, los grupos que respaldan el ajuste y la tabla de valores revelados. `experimentos.json` conserva las evidencias con identificadores originales y posiciones. `ir.ndjson` reconstruye las 588 fichas con cuerdas y registra explícitamente las 17 entradas del inventario sin cuerdas. [Ficha KH0506](https://www.khipufieldguide.com/catalog/KH0506.html).

## Qué se traslada de REA

REA conecta sus herramientas de inspección con un registro de evidencias que conserva identidad, procedencia, cobertura e incógnitas. Una vista resumida puede referirse al registro completo. En su caso de DX-Ball, el equipo contrasta una reconstrucción con el comportamiento original y con una segunda comprobación del artefacto. Aquí la evidencia de origen es la ficha del corpus, el pseudocódigo es una reconstrucción y la prueba revela valores que el modelo no recibió. No existe un oráculo de ejecución del protocolo ancestral. [Contratos de evidencia](https://github.com/morluto/rea/blob/main/docs/reference/mcp-contracts.md) · [Exportación y comparación de evidencia](https://github.com/morluto/rea/blob/main/docs/getting-started/cli.md) · [Caso de verificación](https://rea.tools/showcase/dx-ball/).

| Tipo de afirmación | Ejemplo en Huaranga |
| --- | --- |
| Observación | La ficha contiene los valores 2.214, 2.168 y 46 en las posiciones 67–69 de QU0491. |
| Inferencia matemática | Los tres valores son compatibles con `DIFF(1, 3)` para reconstruir la segunda posición. También permiten la igualdad inversa `SUM(2, 3) = 1`. |
| Comprobación reproducible | El programa ajustado con otras fichas predice 2.168 al ocultar la segunda cuerda. En 86–88 predice 2.384 y la ficha contiene 2.300. |
| Hipótesis histórica | Un recuento, una cuenta paralela o un ajuste administrativo son lecturas abiertas. Los datos de esta prueba no distinguen su función ni la dirección histórica del cálculo. |

## Representación y síntesis

La representación intermedia conserva QU, KH, índice de ficha, identificador de cuerda, orden registrado, grupo, nivel, padre, valor, color, clasificación y estados de cobertura. El motor usa grupos contiguos del catálogo y mantiene los huecos. Los tres valores deben ser positivos, estar observados y pertenecer a un grupo catalogado de exactamente tres colgantes. Se exigen al menos tres grupos evaluables por ficha. Pasan 31 de las 588 fichas con cuerdas, correspondientes a 21 familias documentadas. Los estados ausentes se preservan en la IR y se excluyen de las ecuaciones.

El prototipo enumera una gramática pequeña de expresiones enteras para el valor central. Admite `SUM`, `DIFF`, `PAIR` como copia de una cuerda exterior y `RATIO` como cociente entero. Una expresión aritmética puede tener una guarda de igualdad sobre una cuerda visible. `GROUP` describe un límite catalogado, `REPEAT` detecta igualdad a distancia dos y `TOTAL` identifica sumas exactas hacia una cuerda contigua de un solo grupo. Esas tres operaciones son evidencia estructural en esta entrega. La gramática está fijada y se infiere qué regla usar dentro de ella. Componer varias reglas jerárquicas e inducir producciones recurrentes requeriría particiones nuevas y un presupuesto de complejidad explícito. [Síntesis guiada por sintaxis](https://dspace.mit.edu/entities/publication/bf74e326-5c4c-4a29-867a-cb0bd67fcc9f).

La selección MDL usa un código condicional de dos partes. Suma los bits de una regla, su posible guarda y el peso de confianza, más los bits `−log₂ P(valor)` de los datos de entrenamiento. La distribución de referencia aprende frecuencias del valor central y reserva probabilidad para enteros inéditos mediante código Elias gamma. Los candidatos aplicables combinan esa distribución con una masa sobre el valor predicho. Una excepción cuesta bits y puede hacer que otra regla gane. El costo de estimar la distribución de referencia se comparte entre candidatos. El puntaje no expresa una compresión integral del quipu. [Grünwald y Roos sobre MDL](https://arxiv.org/abs/1908.08484).

## Prueba con información ocultada

Todas las reglas ven solo la primera y la tercera cuerda de cada tripleta de prueba. Se comparan con la moda del entrenamiento, una adaptación del selector de Genome Engine que favorece la constante visible con más coincidencias y el mejor operador aritmético sin guarda por número de coincidencias en entrenamiento. Cuando una regla no aplica se registra la incógnita y se usa la moda al calcular la exactitud global.

| Prueba | Frecuencia | Constante Genome | Regla aritmética simple | MDL |
| --- | ---: | ---: | ---: | ---: |
| Fuera de Inkawasi, 10 familias con procedencia catalogada | 1/57 | 1/57 | 1/57 | 1/57 |
| QU0491 retenido, entrenamiento con otras piezas de Inkawasi | 0/29 | 0/29 | 15/29 | 15/29 |
| Mitad final de QU0491, entrenamiento con la mitad inicial | 0/15 | 2/15 | 6/15 | 6/15 |

La misma ecuación acierta en 7 de 9 casos con 46, 3 de 3 con 47 y 1 de 8 con 44 en la tercera posición. Esta variación amplía la pista de la constante 46 y deja casos que la ecuación no explica. Fuera de Inkawasi, el único acierto procedió de la moda y el programa tuvo peor pérdida que la frecuencia, 15,59 frente a 15,03 bits por tripleta. La regla aritmética simple empató con MDL en los tres ensayos. El valor añadido de MDL en esta ejecución es una forma explícita de comparar explicaciones y penalizar guardas. La elección de la segunda posición parte de la exploración previa de QU0491, así que este diseño es una validación exploratoria.

Se conservan los valores y las tripletas por ficha en dos modelos nulos. El primero permuta la segunda columna. El segundo la gira circularmente y conserva el orden serial de sus valores. Los contrastes comparan la ganancia frente a la constante fija con el mismo peso por familia. Se aplica Benjamini–Yekutieli a los seis contrastes. En QU0491 retenido, la mezcla libre da `p = 0,0002` y el giro circular `p = 0,0374`, con `q = 0,1833` para este último. Las dos pruebas sobre QU0491 comparten un solo archivo arqueológico. La transferencia fuera del archivo usa familias disjuntas del entrenamiento dentro de los vínculos de catálogo conocidos.

## Relación con Huánuco y el top 5

QU1001 es la reproducción moderna basada en la visita de 1549. Sus dos bloques de 2.000 y 1.880 se usan como referencia estructural externa al ajuste. En las 23 colgantes incluidas se observan agrupaciones, pares iguales, repeticiones a distancia dos y proporciones 2:1, pero ningún grupo catalogado de exactamente tres cuerdas que permita aplicar esta prueba. La vista compara estas relaciones con las fichas del top 5 ya generado, cuyas longitudes y coberturas son distintas. QU0098 comparte los patrones de igualdad, repetición y razón 2:1. QU0488 contiene tripletas compatibles con la diferencia de Inkawasi. Las igualdades cuentan como relaciones matemáticas y conservan sus cuerdas fuente. [Ficha de Huánuco y asignación oficial de bloques](https://hackatonquipu.com/bases#ficha-huanuco) · [Archivo de Inkawasi](https://doi.org/10.7183/1045-6635.26.4.512).
