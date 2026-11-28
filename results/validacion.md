# Validación del ranking

La prueba global pregunta si, preservada la cobertura de cada ficha, un orden permutado de valores y colores produce cinco quipus con puntuaciones tan altas como las observadas.

| Medida | Resultado |
| --- | ---: |
| Quinta puntuación observada | 0.794868176 |
| Réplicas | 999 |
| Réplicas con quinta puntuación igual o mayor | 178 |
| **Valor p global (cola superior)** | **0.179** |
| Mediana nula | 0.787629287 |
| Percentil 95 nulo | 0.802607298 |
| Percentil 99 nulo | 0.808482658 |
| Máximo nulo | 0.821799989 |

Se usó la semilla `1549` y el generador PCG64 de NumPy 2.4.4. En cada ficha se movieron juntas las parejas valor–color dentro de cada estrato, definido por los estados originales y la disponibilidad de valor y color. Las posiciones, los cortes físicos y las máscaras de disponibilidad quedaron fijos. Cada réplica volvió a puntuar todas las ventanas y a tomar el máximo por QU. Se usó (1 + excedencias) / (1 + réplicas), contando como empate diferencias de hasta `1e-12` por precisión numérica.

El valor p corresponde a la quinta puntuación global. Los puntajes individuales se usan como medidas descriptivas de similitud con la firma.

## Sensibilidad al peso de valores y color

| Valores / color | Primeros cinco en orden | Sexto | Coinciden con el top 5 principal | Jaccard |
| --- | --- | --- | ---: | ---: |
| 80% / 20% | QU0226, QU0239, QU0434, QU0114, QU0164 | QU0124 | 5/5 | 1.000 |
| 100% / 0% | QU0226, QU0164, QU0114, QU0239, QU0124 | QU0027 | 4/5 | 0.667 |
| 60% / 40% | QU0434, QU0239, QU0158, QU0451, QU0152 | QU0343 | 2/5 | 0.250 |

Los pesos alternativos conservan las 2.526 ventanas evaluables de la comparación principal, incluido el requisito de cobertura cromática.

## Controles de implementación y fuentes

- KH0002 devuelve 14, 16 y 1 cuerdas de los niveles 1, 2 y 3.
- La segunda colgante de QU0291/KH0304 conserva su valor ausente.
- La ventana de Huánuco y su versión con los valores multiplicados por dos puntúan 1 en valores y color. Retirar un valor puntuable vuelve inelegible la ventana.

| Archivo en `data/` | SHA-256 |
| --- | --- |
| `quipus.sqlite` | `68e521b04b7e2b97e17e0615b3e3f497d7a3ba9e4dbf9a83e755535ba4128404` |
| `huanuco/quipus.sqlite` | `82cb5dd139af633f6d0dabca54ab7802842e1b4c6acc7e6c2ac841d2dbe75e89` |

[Quinta puntuación de cada réplica](permutaciones.csv) · [Candidatos](top5.md)
