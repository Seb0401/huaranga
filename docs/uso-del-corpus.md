# Uso del corpus y resultados

La comparación de nivel 2 priorizó cinco quipus entre **118 evaluables** en Medium.
El contraste global dio **p = 0,179** con 999 permutaciones. En 178 réplicas, la
quinta puntuación igualó o superó la observada. La evidencia sigue siendo exploratoria
para la firma de ventanas fijas definida en la sección 3 del plan. El análisis Genome
Engine documenta su búsqueda por grupos físicos y familias. [Ranking](../results/top5.md) ·
[Prueba global](../results/validacion.md) · [Genome Engine](genome/uso-del-corpus.md)

## Fuentes y selección

Se examinaron las 600 entradas de inventario y las 52.706 cuerdas de Open Quipu
Medium del commit `00f56d77fd021ead55177dd046c34340638c2609`. Se ordenaron las
colgantes de nivel 1 dentro de cada ficha por ordinal e identificador. Cada ventana
contiene 26 ordinales únicos y consecutivos. Las posiciones 1–21 y 25–26
requieren valor positivo disponible y color completo. La búsqueda retiene el máximo
por QU y registra la ficha KH y el tramo donde se obtuvo. No se hizo muestreo.
[Edición y procedencia](datos.md) · [Firma y desempates](../plan.md#3-firma-principal)

La ficha moderna QU1001 se usó como referencia. Las seis sumas de sus 23 posiciones
puntuadas son 800, 700, 800, 580, 500 y 500. Los dos tramos observados suman 2.000 y
1.880. Los grupos arqueológicos sirven para revisar cortes, espaciado y correspondencias
después del cálculo. La puntuación pondera 80% la similitud de las proporciones y 20%
el parecido entre repeticiones y cambios de color. [Modelo oficial](https://hackatonquipu.com/bases#ficha-huanuco)

| Resultado por entrada QU | Entradas |
| --- | ---: |
| Evaluable | 118 |
| Sin cuerdas | 17 |
| Con cuerdas y sin colgantes de nivel 1 | 1 |
| Menos de 26 colgantes en su ficha más larga | 242 |
| Sin un tramo con 26 ordinales únicos y consecutivos | 10 |
| Con tramo consecutivo y valores insuficientes | 210 |
| Con valores suficientes y color incompleto | 2 |

Quedaron **2.526 ventanas** evaluables. El inventario de cobertura conserva la primera
causa de exclusión por QU y los conteos de ventanas de cada etapa. Las 482 exclusiones
limitan la interpretación a registros suficientemente largos y completos. [Cobertura por QU](../results/cobertura.csv)

## Evidencia arqueológica

| Puesto | Objeto | Procedencia registrada | Contexto de ficha |
| ---: | --- | --- | --- |
| 1 | QU0226 / KH0232 | Desconocida | AS212, Joslyn Art Museum. [KH0232](https://www.khipufieldguide.com/catalog/KH0232.html) |
| 2 | QU0239 / KH0246 | Leymebamba | UR010, Centro Mallqui. [KH0246](https://www.khipufieldguide.com/catalog/KH0246.html) |
| 3 | QU0434 / KH0449 | Ica/Pisco | UR211, Ethnologisches Museum. [KH0449](https://www.khipufieldguide.com/catalog/KH0449.html) |
| 4 | QU0114 / KH0117 | Ica | AS103/N12, Ethnologisches Museum. [KH0117](https://www.khipufieldguide.com/catalog/KH0117.html) |
| 5 | QU0164 / KH0168 | Ica | AS152, Ethnologisches Museum. [KH0168](https://www.khipufieldguide.com/catalog/KH0168.html) |
| 6 | QU0124 / KH0127 | Entre Ica y Pisco | AS113, Ethnologisches Museum. [KH0127](https://www.khipufieldguide.com/catalog/KH0127.html) |

Los grupos registrados coinciden con uno de los seis cortes de la plantilla en cada
uno de los tres primeros puestos. En el quinto coinciden tres, tras las posiciones 2,
6 y 24. En el sexto coincide uno, tras la 12. El quinto ganó por cercanía numérica,
especialmente en las posiciones 13–21 y 25. El sexto quedó más cerca en 7–12 y 26 y
recuperó mejor el patrón de transiciones cromáticas. Cada ficha identifica los ordinales
y las cuerdas que sustentan esos resultados. [Comparación 5.º–6.º](../results/top5.md#quinto-frente-a-sexto) · [Fichas](../results/fichas.md)

Los finalistas incluyen procedencias de Ica/Pisco y Leymebamba, además de un
caso sin procedencia registrada. La atribución a un contexto histórico compartido
exigiría evidencia independiente. Los límites de los grupos y las subsidiarias
permiten contrastar cada ventana con la organización física del objeto. La prueba
evalúa orden de valores y colores condicionado a las fichas y a la cobertura fijada.

Con un peso de color de 40%, solo dos quipus del top 5 principal permanecen en los
primeros cinco. Con un peso de color de 0%, permanecen cuatro. Esa sensibilidad y
el resultado de las permutaciones justifican revisar los candidatos como hipótesis.
[Detalle de la sensibilidad](../results/validacion.md#sensibilidad-al-peso-de-valores-y-color)
