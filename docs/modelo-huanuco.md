# Modelo de Huánuco

Alejo Rojas propone una reconstrucción a partir de la visita de 1549 a los chupaychos.
La visita aporta testimonios sobre servicios prestados al Inca. La presentación interpreta
ese material como un posible protocolo de reparto laboral. La ficha `QU1001` describe una
reproducción moderna de 26 colgantes y 2 subsidiarias, con el alias histórico de descarga
`QU10001` y sin código KH. Sirve como referencia de comparación y queda fuera del
conjunto de candidatos arqueológicos. [Visita de 1549](https://worldhistorycommons.org/report-general-inspection-chupaychu#doc-text) · [Ficha oficial](https://hackatonquipu.com/bases#ficha-huanuco)

## Hipótesis y medición

La propuesta teórica organiza dos tramos de 2.000. En la ficha descargada, las cuerdas
que el evento asigna a esos tramos producen estos subtotales:

| Tramo | Órdenes de colgantes que entran en la suma | Suma observada |
| --- | --- | ---: |
| Estatal | 1–2, 3–6 y 25 | (800 + 700) + 500 = 2.000 |
| Local | 7–12, 13–21 y 26 | (800 + 580) + 500 = 1.880 |

La suma observada de esos tramos es **3.880**. Los **4.000** del modelo se refieren a
cuatro waranqas, agrupaciones nominales de mil unidades domésticas. La distribución de
dos waranqas por margen del Huallaga describe una división geográfica distinta de los
tramos de servicios. Las subsidiarias 3.1 y 4.1 y las colgantes 22–24 se conservan
en la ficha y quedan fuera de los subtotales de la tabla.
[Explicación y tabla de la organización](https://hackatonquipu.com/bases#ficha-huanuco)

Los cortes que muestra el diagrama son informativos. Los valores de 2–6 cm en
`model_group_spacing` son ilustrativos. En el corpus arqueológico, `group_spacing_cm`
proviene de observaciones de origen y se repite por cuerda. Se puede contrastar la
presencia y el orden de los límites por separado de la distancia física.
[Datos y visualización del modelo](https://hackatonquipu.com/bases#modelo)

## Evidencia para el nivel 2

Al evaluar una ficha, conservar el código QU, el KH, el índice del registro y los
identificadores de las cuerdas. Señalar la regla aplicada, las órdenes incluidas,
los cortes observados, el patrón de color, las sumas y la cobertura de cada dimensión.
Comparar la forma de las proporciones observadas y documentar por separado cualquier
prueba que use el objetivo teórico simétrico.

- **Estructura.** Buscar límites, repeticiones y relaciones de suma. Una correspondencia suma→cuerda debe identificar los términos y la cuerda de destino, además de la regla que los vinculó.
- **Valores.** Trabajar sobre grupos completos cuando la regla lo exija. Informar cuántas cuerdas del tramo tienen valores y tratar las escalas decimales como una hipótesis explícita.
- **Colores.** Comparar repeticiones y transiciones con su cobertura. Una coincidencia apoya compatibilidad estructural. Atribuir un servicio a una cuerda requiere evidencia histórica independiente.

Para priorizar cinco **quipus**, resolver las fichas múltiples de un mismo QU con una
política reproducible y mostrar cuál sostiene cada posición. Comparar el quinto con el
sexto y explicar la evidencia que decide el corte. [Orientación oficial del reto](https://hackatonquipu.com/bases#empezar)

## Controles para el nivel 3

Registrar la puntuación, las tolerancias, la cobertura mínima y las reglas de desempate
antes de interpretar el ranking. Para preguntar si el orden aporta evidencia, permutar
cuerdas dentro de cada ficha, manteniendo juntos valor, color y estados de la cuerda.
Si el contraste conserva la estructura de grupos o la jerarquía de ramas, explicitar
la unidad que se permuta y los atributos que permanecen fijos. Aplicar el mismo
procedimiento de búsqueda, incluidos los cortes y pesos explorados, a las fichas y a
cada réplica. Reportar cuántas fichas o dimensiones quedaron sin evaluar y por qué.

Para `B` réplicas, el valor empírico de cola superior es
`(1 + réplicas con puntuación >= observada) / (B + 1)`. Con 1.000 réplicas, la
resolución mínima es cercana a 0,001. Para 583 contrastes, el primer umbral de
Benjamini–Hochberg a 0,05 ronda 0,000086. Registrar el número real de contrastes y
réplicas, e interpretar el resultado según el diseño y la resolución obtenida.
Una prueba global con el máximo de cada réplica puede responder si el mejor resultado
del corpus supera lo esperable bajo el procedimiento completo.

La reconstrucción y sus variantes sintéticas pueden verificar que la implementación
recupere un patrón conocido. Para comprobar robustez, documentar qué cambia al retirar
una dimensión, variar tolerancias o cambiar la política de faltantes. El corpus y
la hipótesis se estudian con las limitaciones de sus registros y su contexto.
