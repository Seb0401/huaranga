# Resultados y uso del corpus

Huaranga generó cinco candidatos que se pueden revisar cuerda por cuerda. El resultado aritmético más sólido apareció en el archivo de Inkawasi, que también contiene la pieza con mayor similitud estructural con Huánuco. La resta por constante y el alineamiento con la réplica responden a preguntas distintas y tienen sus propias pruebas estadísticas.

## Las cinco piezas

| Puesto | Pieza | Procedencia catalogada | Similitud |
| ---: | --- | --- | ---: |
| 1 | QU0488 · KH0503 | Inkawasi | 0,7173 |
| 2 | QU0168 · KH0172 | Pachacamac | 0,6554 |
| 3 | QU0072 · KH0073 | Desconocida | 0,6544 |
| 4 | QU0160 · KH0164 | Ocucaje | 0,6496 |
| 5 | QU0098 · KH0101 | Huacho | 0,6478 |

El quinto puesto supera por 0,0023 al sexto, QU0153 · KH0157. La [demo conjunta](../../demo/index.html#comparar) muestra la comparación por dimensión. El resultado depende del peso de las proporciones. Al retirar esa dimensión, cambian los cinco integrantes del top. Ningún alineamiento supera la corrección de Benjamini–Yekutieli al 5 %. Las cinco piezas son candidatas para revisión arqueológica.

## Hallazgo aritmético

En 14 de los 22 grupos completos de tres de QU0488 se cumple `primera − 15 = tercera`, con la constante en la segunda posición. Por ejemplo, `106 − 15 = 91`. El análisis buscó los seis órdenes posibles de los papeles «total» y «constante» en 31 fichas, sin fijar previamente el valor de la constante. Cada mezcla independiente de las tres columnas vuelve a buscar el mejor patrón y conserva los valores propios de cada posición. Seis fichas pasan la corrección por 31 pruebas. Las seis pertenecen a Inkawasi y representan un solo archivo. Es una recuperación computacional de contabilidad documentada, con evidencia para acotar la atribución. [Clindaniel, cap. 4](https://dash.harvard.edu/entities/publication/9d33330d-3b2b-4fec-a8f1-91c310ba2034) · [Urton y Chu, excavaciones y archivo](https://doi.org/10.7183/1045-6635.26.4.512).

El barrido señala específicamente a **QU0491 · KH0506 · UR269**. Siete de sus 29 tripletas completas cumplen `primera − 46 = segunda`, con el 46 en la tercera posición. Por ejemplo, las posiciones 67–69 registran `2.214 − 46 = 2.168`. Hay dos excepciones entre las nueve tripletas con el 46 en esa posición. El catálogo del KFG ya recoge sumas que involucran el 46 en esta pieza. Aquí se cuantifica la operación repetida dentro de un mismo grupo y se muestran sus excepciones. [Ficha KH0506](https://www.khipufieldguide.com/catalog/KH0506.html) · [Sumas de KH0506 en el Khipu Field Guide](https://www.khipufieldguide.com/notebook/fieldmarks/pendant_pendant_sum/html/KH0506.html).

La prueba de sensibilidad por desplazamientos circulares preserva el orden serial de cada columna. QU0491 obtiene p local 0,0012 y q ajustado 0,129. QU0488 obtiene p local 0,0021 y el mismo q ajustado. La frecuencia observada se puede verificar en las cuerdas y su rareza depende del nulo. Con el nulo circular, ninguna de las 31 fichas pasa el corte corregido del 5 %.

## Comparación con Huánuco

Se aplicaron los criterios a las 600 entradas del inventario Medium. 583 piezas contienen 588 fichas con cuerdas. La unidad de análisis es `(quipu_id, record_index)`. La unidad de selección es la familia. Se agruparon identificadores KH compartidos, alias de la misma serie, KH0035–KH0041 y los archivos de Inkawasi y Puruchuco. Agrupar el archivo de Inkawasi evita presentar como réplicas independientes piezas con operaciones y valores vinculados. Se conservan las procedencias y los museos para revisar el contexto de cada pieza. [Corpus Medium](https://github.com/open-quipu/quipus#medium-the-research-schema) · [Serie KH0035–KH0041](https://www.khipufieldguide.com/catalog/KH0037.html) · [Contabilidad en Puruchuco](https://doi.org/10.1126/science.309.5737.1008).

El motor construye grupos contiguos en el orden registrado. Para aproximar los seis componentes, busca cuatro grupos consecutivos, de los que al menos tres deben contener dos o más cuerdas, y luego dos grupos vecinos de hasta tres cuerdas cada uno. Puede haber hasta tres grupos intermedios entre ambos segmentos. Cada componente requiere un grupo identificado y valores observados. 46 fichas tienen al menos una ventana evaluable. Este filtro acota la pregunta a paralelos completos dentro de una ventana y reduce la cobertura en piezas fragmentadas, con agrupación ausente o con otra organización.

| Componente | Peso | Comparación |
| --- | ---: | --- |
| Proporciones | 45 % | Participación de cada grupo y de los dos bloques. La forma plana pierde mérito cuando borra el contraste entre componentes. |
| Perfil ordinal | 20 % | Valor acumulado dentro de cada grupo a 20 %, 40 %, 60 % y 80 % de su longitud ordinal. |
| Grupos | 15 % | Cercanía del número de cuerdas en los seis roles. |
| Repetición | 12 % | Tasas de igualdad a distancia uno y dos, más igualdad entre el primer componente de cada bloque y entre los dos cierres. |
| Color | 8 % | Igualdad de códigos Ascher completos a distancias uno y dos y contraste entre cierres. La cobertura cromática limita la evidencia. |

La ficha QU1001 asigna las posiciones 1–2, 3–6 y 25 al bloque estatal de 2.000. Las posiciones 7–12, 13–21 y 26 forman el bloque local de 1.880. Las posiciones 22–24 suman 148 y quedan fuera. Las subsidiarias 3.1 y 4.1 se conservan en la referencia. El total comparado es 3.880. Los 4.000 corresponden a cuatro waranqas en la fuente administrativa. Las proporciones permiten comparar escalas y el espaciamiento de la réplica es ilustrativo. [Ficha oficial cuerda por cuerda](https://hackatonquipu.com/bases#ficha-huanuco).

Para el valor p local se permutan 4.999 veces los valores observados en cada ficha. En cada réplica se conserva el orden de registros, grupos, colores y máscara de ausencias, y se repite la búsqueda de la mejor ventana. Después se aplica Benjamini–Yekutieli a las 46 fichas evaluables. La réplica y su versión a escala ×3 puntúan 1,00. La réplica con valores reordenados, un control construido con la misma ficha, puntúa 0,658. La incertidumbre restante incluye la cobertura del corpus, los pesos fijados durante la exploración y la falta de una muestra externa para validar el género histórico.

## Bigramas cromáticos y subtotales vecinos

- **Predicción.** Se compararon cuatro modelos logísticos sobre 20.120 pares evaluables. El primero usa estructura, tamaños, posiciones y procedencia. El segundo añade efectos aditivos de color y frecuencias cromáticas. El tercero añade una interacción por bigrama ordenado. El cuarto usa solo los colores individuales. Los pliegues retienen familias completas y solo el entrenamiento define el vocabulario. También se retuvieron por turno Pachacamac, Inkawasi y Leymebamba. Las pérdidas se promedian por familia y el intervalo se obtiene re-muestreando familias. El bigrama no produjo una mejora fuera de muestra. Para la prueba de enriquecimiento, el nulo conserva los histogramas de valores por grupo y color primario. La regla describe una probabilidad, con ejemplos concordantes y discordantes para el mismo bigrama `BG-W → AB:W` en QU0450.
- **Contexto cromático.** KH0037 presenta siete grupos `W–LC` descritos por los Ascher. Hyland y Clindaniel investigaron la seriación y el uso de patrones de color en contextos contables. El aporte aquí es medir la capacidad predictiva incremental y documentar sus límites. [Ficha KH0037](https://www.khipufieldguide.com/catalog/KH0037.html) · [Hyland, 2016](https://research-repository.st-andrews.ac.uk/handle/10023/9237) · [Clindaniel, 2019](https://dash.harvard.edu/entities/publication/9d33330d-3b2b-4fec-a8f1-91c310ba2034).
- **Otros motivos.** La recurrencia a distancia dos quedó como hipótesis exploratoria sin respaldo concluyente en la mitad reservada. El grupo seguido por una cuerda con su suma muestra exceso bajo mezcla global de valores. El exceso pierde apoyo cuando solo se mezclan los valores entre grupos de una sola cuerda dentro de la misma ficha. Los dos resultados quedan en `experimentos.json`.

## Evidencia visual y fotografías

Los 600 registros contienen 508 enlaces principales, 77 miniaturas y 15 entradas sin enlace. Los JPG del Khipu Field Guide incluyen reconstrucciones esquemáticas. `quipu_id` y los identificadores KH vinculan el inventario con la pieza, con independencia de la ubicación en píxeles de cada cuerda. Las consultas para comprobar enlaces directos de KH0037 y KH0465 no devolvieron los JPG. La auditoría contó las rutas, consultó las fichas y verificó el proceso de generación del KFG. Quedan por verificar la disponibilidad de cada imagen, su resolución, los derechos y la existencia de anotaciones por cuerda. [Proceso de render del Khipu Field Guide](https://www.khipufieldguide.com/databook/KhipuRendering.html) · [Política de atribución y permiso para imágenes de su blog](https://khipufieldguide.ghost.io/how-to-submit-a-post/).

La prueba de concepto usa SVG propios sobre las cuerdas de nivel 1. Cada detección exporta identificadores, posiciones, valor, color, regla aritmética, evidencia estadística y coordenadas de caja en el SVG. Los arcos señalan relaciones exactas. Las subsidiarias de una detección quedan en JSON con sus posiciones de catálogo. Se puede evaluar detección de puntos de unión y extremos o segmentación de instancia para escenas reales donde las cuerdas se cruzan. Roboflow o YOLO requerirían un conjunto autorizado, anotado y separado por pieza. [Tareas de YOLO](https://docs.ultralytics.com/tasks).
