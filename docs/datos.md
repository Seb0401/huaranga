# Datos y consultas

La revisión usa Open Quipu en el commit `00f56d77fd021ead55177dd046c34340638c2609`, enlazado por
la web del evento. Los 46 archivos de datos del commit se comprueban con el
[manifiesto SHA-256 publicado](open-quipu.sha256). Los archivos de Figshare y Zenodo se
comprueban con sus MD5 publicados. Para los materiales de la web del evento sin
checksum publicado, el descargador comprueba el formato y el script SQLite verifica los
ejemplos de la ficha y el corpus. [Open Quipu](https://github.com/open-quipu/quipus/tree/00f56d77fd021ead55177dd046c34340638c2609) · [Datos oficiales](https://hackatonquipu.com/bases#recursos)

## Inventario local

| Recurso | Ruta desde `data/` | Contenido y uso |
| --- | --- | --- |
| Open Quipu Medium | `quipus.sqlite`, `cords.csv`, `quipus.csv` | Inventario de 600 entradas y 52.706 cuerdas. Base principal para seguir jerarquías y comparar fichas. |
| Open Quipu Small | `small/` | SQLite y dos CSV. 37.526 cuerdas de nivel 1, útiles para una búsqueda inicial de secuencias. |
| Open Quipu Large | `large/quipus.sqlite`, `large/csv/` | SQLite y 39 CSV de tablas. Añade nudos, colores, mediciones, tablas OKR, registro de 702 códigos KH y referencias de curación. |
| Modelo de Huánuco | `huanuco/` | SQLite, inventario, cuerdas, espaciado, diagrama y presentación. 28 cuerdas de la reconstrucción moderna. |
| Material oficial | `evento/` | Bases en HTML y Markdown, portada, guía de reconstrucción y kit gráfico. |
| OKR 2.1.0 | `fuentes/okr/` | Archivo de Zenodo con las bases originales, registro KH y materiales de archivo. |
| Open Quipu | `fuentes/open-quipu/` | Documentación, avisos MIT y sumas de control originales. |
| Fuentes de Huánuco | `fuentes/historia/` | Extracto de la visita de 1549 y estudio de Murra. |
| KBCR | `fuentes/kbcr/` | XLSX, CSV, figuras y censo de colecciones. Referencia bibliográfica para fichas individuales. |

El perfil `principal` obtiene Medium, Huánuco, los materiales del evento y la
documentación de Open Quipu. `completo` obtiene todas las filas de la tabla anterior.
Los archivos oficiales se pueden actualizar explícitamente con `--actualizar`.
Una referencia SHA-256 para citar la versión de la base de Huánuco consultada
el 28 de noviembre de 2026 es `82cb5dd139af633f6d0dabca54ab7802842e1b4c6acc7e6c2ac841d2dbe75e89`.

## Claves y campos de Medium

| Campo | Interpretación |
| --- | --- |
| `quipu.quipu_id` | Identificador QU de la entrada de inventario. |
| `quipu.okr_ids` | Arreglo JSON ordenado de identificadores KH. El índice del JSON empieza en 0. |
| `cord.record_index` | Posición desde 1 dentro de `okr_ids`. Usar `(quipu_id, record_index)` para construir una secuencia o jerarquía. |
| `cord.cord_id` | Identificador único de cuerda. Úsalo para desempatar ordinales y enlazar subsidiarias. |
| `recorded_order` | Ordinal de origen. El orden de las subsidiarias se interpreta entre cuerdas del mismo padre. |
| `okr_level`, `parent_cord_id` | Nivel y vínculo de parentesco registrado. Hay niveles negativos. La extracción de colgantes principales usa `okr_level = 1`. |
| `okr_classification` | Clasificación de origen. `T` señala cuerdas orientadas hacia arriba en el ejemplo oficial. Que sean totales es una hipótesis que se prueba con relaciones concretas. |
| `total_value`, `value_status` | Suma derivada de contribuciones de nudos aceptadas y estado de disponibilidad. Conserva `NULL` en cálculos y cobertura. |
| `color_pattern`, `color_status` | Expresiones cromáticas originales y cobertura. La barra vertical separa expresiones distintas. Conserva la cadena original para inspección. |
| `okr_group_id`, `group_spacing_cm` | Grupo y separación registrada tras ese grupo. Cuenta la separación una vez dentro de la ficha y conserva los ceros registrados. |

Medium y Large comparten sus tablas curadas. Un CSV puede representar tanto `NULL` como
una cadena vacía con una celda vacía. SQLite distingue ambos. Para medir longitudes o
distancias de anclaje se consultan las tablas de origen de Large.
[Esquema SQL y proceso de curación](https://github.com/open-quipu/quipus-processing/tree/bbe2760fbbadfa03faf72d2ef42fb0e11ccb1706) · [Diccionario de Open Quipu](https://github.com/open-quipu/quipus/blob/00f56d77fd021ead55177dd046c34340638c2609/README.md)

## Cobertura comprobada

En Medium, **583 de 600** entradas QU tienen cuerdas. Hay **588 fichas** con cuerdas y cinco
entradas QU enlazan más de una ficha KH. Small tiene 582 entradas QU con alguna cuerda
de nivel 1. Usa estos denominadores para distinguir inventario, registros y objetos
que pasan los filtros de una regla.

| Estado numérico de la cuerda | Filas Medium |
| --- | ---: |
| `available` | 35.761 |
| `no_knots` | 16.811 |
| `invalid_contribution` | 133 |
| `omitted_knots` | 1 |

El color está completo en 51.357 cuerdas, parcial en 77 y ausente en 1.272.
Medium registra 271 cuerdas con clasificación `T`, 195 de ellas con valor numérico.

## Primera consulta

Abre `data/quipus.sqlite` en un visor SQLite y ejecuta esta consulta de ficha completa.
Para estudiar Puruchuco, cambia los parámetros a `QU0291` y `KH0304`, filtra por nivel 1
y ordena por `recorded_order, cord_id`.

```sql
SELECT kh.value AS kh, c.cord_id, c.okr_level, c.parent_cord_id,
       c.recorded_order, c.total_value, c.value_status,
       c.color_pattern, c.color_status, c.okr_group_id, c.group_spacing_cm
FROM quipu AS q
JOIN json_each(q.okr_ids) AS kh
JOIN cord AS c
  ON c.quipu_id = q.quipu_id
 AND c.record_index = CAST(kh.key AS INTEGER) + 1
WHERE q.quipu_id = 'QU0001' AND kh.value = 'KH0002'
ORDER BY c.okr_level, c.parent_cord_id, c.recorded_order, c.cord_id;
```

`QU0001 / KH0002` tiene 14 cuerdas de nivel 1, 16 de nivel 2 y una de nivel 3. En
`QU0291 / KH0304`, la primera colgante vale 1 y la segunda tiene valor ausente. Ambos
casos se comprueban con `python scripts/verificar_corpus.py`. [Guía de reconstrucción](https://hackatonquipu.com/recursos/guia-reconstruir-un-quipu.pdf) · [Primera consulta del reto](https://hackatonquipu.com/bases#recursos)

## Cobertura de la búsqueda de Huaranga

Esta consulta reproduce el filtro de [plan.md](../plan.md) para Medium. Una ventana tiene
26 ordinales de nivel 1 consecutivos y únicos dentro de la ficha. Para el puntaje se
usan los valores y colores de las posiciones 1–21 y 25–26. La consulta cuenta ventanas
y quipus antes de aplicar cualquier medida de similitud.

```sql
WITH ordinales AS (
    SELECT *, COUNT(*) OVER (
        PARTITION BY quipu_id, record_index, recorded_order
    ) AS repeticiones
    FROM cord
    WHERE okr_level = 1
),
ventanas AS (
    SELECT quipu_id, recorded_order,
           LEAD(recorded_order, 25) OVER orden AS ultimo,
           SUM(recorded_order IS NULL OR repeticiones > 1)
               OVER completa AS ordinales_invalidos,
           SUM(valor_util) OVER cabeza + SUM(valor_util) OVER cola AS valores,
           SUM(color_util) OVER cabeza + SUM(color_util) OVER cola AS colores
    FROM (
        SELECT *,
               CASE WHEN value_status = 'available'
                         AND typeof(total_value) IN ('integer', 'real')
                         AND total_value > 0 THEN 1 ELSE 0 END AS valor_util,
               CASE WHEN color_status = 'complete'
                         AND NULLIF(TRIM(color_pattern), '') IS NOT NULL
                    THEN 1 ELSE 0 END AS color_util
        FROM ordinales
    )
    WINDOW orden AS (PARTITION BY quipu_id, record_index ORDER BY recorded_order, cord_id),
           completa AS (orden ROWS BETWEEN CURRENT ROW AND 25 FOLLOWING),
           cabeza AS (orden ROWS BETWEEN CURRENT ROW AND 20 FOLLOWING),
           cola AS (orden ROWS BETWEEN 24 FOLLOWING AND 25 FOLLOWING)
),
elegibles AS (
    SELECT * FROM ventanas
    WHERE ultimo = recorded_order + 25 AND ordinales_invalidos = 0
)
SELECT '26 ordinales válidos' AS requisito, COUNT(*) AS ventanas, COUNT(DISTINCT quipu_id) AS qu
FROM elegibles
UNION ALL
SELECT '23 valores positivos', COUNT(*), COUNT(DISTINCT quipu_id)
FROM elegibles WHERE valores = 23
UNION ALL
SELECT '23 valores y 23 colores', COUNT(*), COUNT(DISTINCT quipu_id)
FROM elegibles WHERE valores = 23 AND colores = 23;
```

La última fila devuelve 2.526 ventanas en 118 quipus. Solo las 23 posiciones puntuadas
requieren valor y color completos. La consulta conserva las tres posiciones intermedias
22–24 en la secuencia.
