# Plan — Hackatón Global del Quipu 2026

Huaranga busca quipus arqueológicos que compartan rasgos observables con la reconstrucción de Huánuco de Alejo Rojas, basada en la visita de 1549. La unidad de evidencia es un tramo de cuerdas identificable dentro de una ficha.

## 1. Pregunta y entregable

| Nivel | Resultado |
| --- | --- |
| **2 · Principal** | Cinco quipus distintos, con la ficha KH y las cuerdas que sustentan cada posición. Incluir el sexto para explicar el corte. |
| 1 · Secundario | Ranking de quipus evaluables, con cobertura y motivos de exclusión. |
| 3 · Secundario | Contraste global de si cinco quipus alcanzan puntuaciones tan altas bajo un orden aleatorio de los atributos de sus cuerdas. |

La similitud describe la estructura observada. Una identificación del género o del servicio registrado requeriría evidencia histórica adicional. [Preguntas oficiales](https://hackatonquipu.com/bases#seccion-3) · [Ejemplos de entrega](https://hackatonquipu.com/bases#ejemplos)

## 2. Datos disponibles y cobertura

| Recurso | Ruta desde `data/` | Uso |
| --- | --- | --- |
| Medium | `quipus.sqlite` | Corpus de trabajo. Hay 600 entradas QU, 52.706 cuerdas y 588 fichas con cuerdas correspondientes a 583 entradas QU. |
| Huánuco | `huanuco/quipus.sqlite` | Referencia moderna QU1001, con 26 colgantes, 2 subsidiarias y 7 grupos del modelo. El ranking usa el corpus arqueológico. |
| Small | `small/quipus.sqlite` | Consulta rápida de las 37.526 colgantes de nivel 1. |
| Large | `large/quipus.sqlite` | Mediciones y tablas originales para contrastar fichas seleccionadas. |
| Guías y fuentes | `evento/`, `huanuco/`, `fuentes/` | Bases, guía, presentación, diagrama, OKR 2.1.0, KBCR y bibliografía. |

Los archivos se comprueban con `python scripts/descargar_datos.py completo --verificar` y `python scripts/verificar_corpus.py`. Cada integrante puede descargarlos de origen con `python scripts/descargar_datos.py completo`. Git versiona las instrucciones y el código. El directorio local `data/` está excluido. [Catálogo](docs/datos.md) · [Recursos oficiales](https://hackatonquipu.com/bases#recursos) · [Condiciones de uso](https://hackatonquipu.com/bases#seccion-8)

| Filtro acumulado sobre Medium | Quipus QU | Ventanas |
| --- | ---: | ---: |
| 26 ordinales de nivel 1 consecutivos y únicos en la ficha | 330 | 24.880 |
| Valor numérico positivo disponible en las 23 posiciones puntuadas | 120 | 2.684 |
| Valor disponible y color completo en esas 23 posiciones | **118** | **2.526** |

Estos conteos miden cobertura. La búsqueda principal puede ordenar 118 quipus con la misma regla y reportará las causas de exclusión para las otras 482 entradas QU, incluidas las entradas sin cuerdas. El alcance queda condicionado a la longitud, el orden y la cobertura de la ficha. [Consulta de cobertura](docs/datos.md#cobertura-de-la-búsqueda-de-huaranga)

## 3. Firma principal

Puntuar ventanas de 26 colgantes de nivel 1. Conservar el orden por `recorded_order, cord_id` dentro de `(quipu_id, record_index)`, recoger las subsidiarias para inspección y exigir ordinales consecutivos y únicos para el cálculo principal. Registrar saltos, repeticiones y faltantes como parte de la cobertura. [Guía del modelo](https://hackatonquipu.com/bases#modelo)

| Posiciones relativas | Suma en la referencia | Papel en el modelo |
| --- | ---: | --- |
| 1–2 | 800 | Tramo estatal |
| 3–6 | 700 | Tramo estatal |
| 7–12 | 800 | Tramo local |
| 13–21 | 580 | Tramo local |
| 22–24 | — | Intervalo que conserva su lugar en la secuencia |
| 25 | 500 | Final del tramo estatal |
| 26 | 500 | Final del tramo local |

La ficha observada suma **2.000 y 1.880** en los dos tramos, con total **3.880** sobre las 23 colgantes seleccionadas. Los **4.000** y la simetría pertenecen al modelo teórico. Las dos subsidiarias, los espacios ilustrativos en centímetros y el intervalo 22–24 se documentan en la evidencia. [Ficha oficial](https://hackatonquipu.com/bases#ficha-huanuco) · [Contexto histórico](docs/modelo-huanuco.md)

- **Valores.** Sumar las seis secciones y dividir cada suma por el total de esas secciones. La referencia es `[800, 700, 800, 580, 500, 500] / 3880`. La similitud es `1 - 0,5 × suma de diferencias absolutas`. Comparar proporciones permite buscar formas a escalas distintas sin asumir una unidad administrativa para el candidato.
- **Color.** En las posiciones 1–21 y en el par 25–26, comparar si cada par adyacente presenta repetición o cambio del código completo. Huánuco tiene 11 repeticiones y 10 cambios en esos 21 pares. La similitud es la media de la proporción de repeticiones y la de cambios recuperados. Conservar los códigos originales para mostrar evidencia.
- **Estructura.** La ventana, los cortes y el orden relativo ya delimitan la comparación. Mostrar qué cortes coinciden con grupos registrados en cada ficha. Usar `model_group_spacing` en Huánuco y `okr_group_id` en Medium. El espaciado arqueológico se muestra una vez por grupo cuando existe.
- **Puntuación.** Fijar `0,8 × valores + 0,2 × color` antes del ranking. Son pesos propuestos para priorizar el patrón numérico y conservar evidencia cromática. El análisis de sensibilidad compara 100/0 y 60/40 sobre el mismo conjunto evaluable.

Para cada ficha conservar su ventana de mayor puntuación. Por cada QU usar la ficha con el mayor puntaje y mostrar su código KH y la cantidad de ventanas evaluadas. Los empates se resuelven por identificador QU, índice de ficha e inicio de ventana, usando la puntuación sin redondear. Comparar los puestos quinto y sexto por contribución de valores, color y cortes visibles.

El árbol de sumas, los pares repetidos y las cuerdas de clasificación T quedan como evidencia de revisión para finalistas. Para atribuir una suma a una cuerda, mostrar los términos, la cuerda de destino y la relación física documentada. Una marca `T` por sí sola indica orientación en el ejemplo oficial.

## 4. Validación

1. **Controles de implementación.** Reproducir los conteos de KH0002, el faltante de QU0291/KH0304 y los subtotales de QU1001. La ventana exacta de la referencia moderna debe obtener ambas similitudes iguales a 1. Probar también un ejemplo escalado y otro con un valor ausente en una posición puntuable.
2. **Permutación.** Usar 999 réplicas con semilla fija. Dentro de cada ficha, permutar juntas las parejas valor–color entre colgantes con los mismos estados de valor y color y la misma condición de dato utilizable según el filtro. Conservar las posiciones, los límites físicos y la máscara de datos utilizables. La prueba pregunta qué aporta el orden de valores y colores condicionado a esa cobertura.
3. **Estadístico global.** En cada réplica aplicar la misma búsqueda de ventanas, los mismos pesos y el mismo agrupamiento por QU. Comparar la quinta puntuación observada con la distribución de quintas puntuaciones simuladas. Calcular `(1 + número de réplicas con quinta puntuación igual o mayor) / (B + 1)`. Es un resultado del conjunto del ranking. La evidencia individual de cada candidato se describe mediante sus cuerdas y componentes.
4. **Sensibilidad y revisión.** Informar qué puestos cambian con los pesos fijados de antemano y qué fichas tienen explicaciones alternativas. Revisar las seis fichas visualmente con Medium, y consultar Large o la bibliografía si un detalle físico resulta decisivo.

## 5. Implementación y equipo

Empezar con Python 3.11 y SQLite. Una primera versión CLI o notebook debe producir el ranking, las fichas de evidencia y el contraste desde los SQLite locales. El dibujo de cuerdas y la interfaz son mejoras si el flujo reproducible ya funciona. [Formatos de demo admitidos](https://hackatonquipu.com/bases#ejemplos)

| Responsable propuesto | Primer resultado | Extensión si hay tiempo |
| --- | --- | --- |
| P1 · Modelo | Verificar la tabla de Huánuco y escribir las reglas de comparación | Revisar los seis finalistas y los casos que contradicen la firma |
| P2 · Motor | Cargar fichas, generar ventanas, puntuar y exportar resultados | Añadir evidencia de grupos, ramas y sumas |
| P3 · Validación y demo | Ejecutar el contraste y preparar una demo reproducible | Dibujar la ficha con cuerdas y marcas sobre la ventana |
| Todos | Revisar uso del corpus, slides, accesibilidad del repo y pitch | Ensayar las duraciones que figuran en las bases |

Trabajar en ramas con PR a `main`. Documentar el uso de IA en README. El equipo debe poder explicar cada decisión y reproducir la demo. [Originalidad y transparencia](https://hackatonquipu.com/bases#seccion-9)

## 6. Hitos y entrega

| Cuándo (Lima/Bogotá) | Meta |
| --- | --- |
| Sáb. 28, antes del checkpoint de 18:00–20:00 | Mostrar la cobertura, una ficha recorrida de extremo a extremo y el estado del primer ranking. |
| Sáb. 28, después del checkpoint | Fijar resultados, ejecutar el control, revisar las seis fichas y preparar la demo y las láminas. |
| Dom. 29, antes de 09:15 | Comprobar acceso público del repo, enlace de las slides, documento de uso del corpus, demo y formulario. Añadir el video si el equipo es remoto. |
| Dom. 29, 10:00 | Inicio oficial de presentaciones. Las bases dan dos duraciones de pitch. Confirmar la duración en el canal del equipo. |

- [x] Corpus, ficha moderna y materiales descargados y comprobados.
- [x] Licencia MIT del proyecto y declaración de IA para la preparación de datos.
- [x] Ranking de cinco quipus, sexto puesto y cobertura de exclusiones. [Resultados](results/top5.md)
- [x] Resultado del contraste y análisis de sensibilidad. [Validación](results/validacion.md)
- [x] Documento de uso del corpus, comando reproducible y declaración de IA del análisis. [Uso del corpus](docs/uso-del-corpus.md)
- [x] Demo para el jurado. [Abrir demo local](demo/index.html)
- [ ] Repositorio público, presentación, formulario y video si corresponde.

Para el pitch, mostrar primero la referencia observada y el número de quipus evaluables. Recorrer una ficha y comparar el quinto y el sexto puesto. Cerrar con la distribución del contraste, la cobertura y los límites de inferencia. [Entregables oficiales](https://hackatonquipu.com/bases#seccion-11) · [Cronograma](https://hackatonquipu.com/bases#seccion-18)
