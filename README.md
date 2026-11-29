# Huaranga — Hackatón Global del Quipu 2026

**Equipo Void** · Sebastián Raúl Barreda Bejarano · Esteban Daniel Villagarcia Campos · Fernando Alejandro Lizarraga Barrios

Huaranga usa la reconstrucción del Quipu de Huánuco (visita de 1549, modelo de A. Rojas) como **quipu consulta**: la alinea con cada
registro del corpus arqueológico a escalas decimales y somete cada hallazgo a dos modelos nulos. El resultado principal es un
**top 5 de quipus con evidencia cuerda por cuerda y la prueba de que su parecido no es casual**.

| | Nivel | Pregunta | Dónde se responde |
| --- | --- | --- | --- |
| **Principal** | **2** | ¿Cuáles son los cinco quipus arqueológicos del corpus que mejor representan el género del modelo etnohistórico y qué evidencias sustentan su selección? | [Top 5](results/motor/huanuco_canonico/top5.md) · web: Inicio, Ranking, Ficha, Pesos |
| Secundaria | 1 | ¿Qué quipus del corpus presentan patrones estructurales, numéricos y cromáticos compatibles con el modelo etnohistórico? | [Ranking de los 575 registros](results/motor/huanuco_canonico/ranking.csv) · web: Ranking, Ficha |
| Secundaria | 3 | ¿Cómo demostrar que las correspondencias identificadas responden a una regularidad verificable y no a una coincidencia? | [Validación](results/motor/huanuco_canonico/validacion.md) · web: Validación, Laboratorio |

**Respuesta al nivel 2:** UR144 (QU0368/KH0384, valle de Pisco), AS138 (QU0150/KH0154, Ica), UR232 (QU0454/KH0469, Huacho),
UR229 (QU0451/KH0466, Ica) y UR280 (QU0504/KH0519, Incahuasi). Son los únicos de 575 registros que superan a la vez N1
(su orden no es casual) y N2 (el orden de Huánuco encaja mejor que órdenes alternativos), a nivel nominal. Ninguno sobrevive a
la corrección de Benjamini-Hochberg con ambos nulos a la vez: son **candidatos priorizados para revisión arqueológica**, no
identificaciones. [Uso del corpus](docs/motor/uso-del-corpus.md)

## Proyecto desplegado

**https://huaranga.vercel.app** — web del proyecto (Next.js + función Python en Vercel) que ejecuta en vivo
el motor `huaranga.motor` sobre el corpus Medium. Secciones:

| Sección | Qué permite hacer | Pregunta |
| --- | --- | --- |
| Modelo | Explorar las 23 cuerdas del modelo canónico de Huánuco y la versión 1549 | — |
| Ranking | Filtrar los 588 registros por nivel de evidencia y p; histograma de p N1 | 1 y 2 |
| Ficha | Alinear un registro con el modelo en vivo, cuerda por cuerda, y calcular N1/N2 con réplicas y semilla elegidas | 1 y 3 |
| Pesos | Mover los pesos y ver cómo se reordenan los candidatos (Jaccard, 5.º frente a 6.º) | 2 |
| Laboratorio | Escribir un quipu (o partir de controles positivos y negativos) y someterlo al motor y a los dos nulos | 3 |
| Validación · Uso del corpus | Informes generados por el motor | 3 y entregable 5 |

La web no incluye el corpus: la función lo descarga de github.com/open-quipu/quipus y comprueba su SHA-256.
Para ejecutarla en local:

```sh
python web/scripts/sync.py          # copia el motor y los resultados versionados a web/
cd web && npm install
npm run dev:py                      # API en :8000 (requiere fastapi, uvicorn y numpy)
npm run dev                         # http://localhost:3000
```

`tests/test_web_sync.py` comprueba que la copia del motor en `web/api/py` sea idéntica a `src/huaranga/motor`.

## Demo para el jurado

Abre [demo/index.html](demo/index.html) en un navegador desde la copia clonada.
La demo funciona sin servidor ni conexión. Muestra los rankings de la firma del plan y
Genome Engine, por qué cambia la selección, la evidencia cuerda por cuerda y el corte
entre quinto y sexto de ambos métodos. El histograma usa las 999 réplicas de la firma del plan.

## Datos

**Medium** es la edición de trabajo. Incluye 52.706 cuerdas y vínculos entre cuerdas padre y
subsidiarias. El conjunto local completo añade Small, Large, la ficha de Huánuco, las bases,
la guía de reconstrucción y los archivos complementarios de OKR y KBCR.

Los archivos de origen se guardan en `data/`. Los motores generan sus resultados y visores locales en `results/`. Git ignora las exportaciones nuevas de ambos directorios. Los archivos ya versionados en `results/` corresponden a los informes y la demo conjunta. Las bases del evento requieren autorización escrita para redistribuir el corpus fuera de la hackatón. Los SQLite y CSV de origen y los artefactos que permiten recuperar fichas sustancialmente completas, incluidos JSON, NDJSON, HTML y SVG generados, deben permanecer en el entorno autorizado. [Corpus Open Quipu](https://github.com/open-quipu/quipus) · [Condiciones de uso del evento](https://hackatonquipu.com/bases#seccion-8).

## Descargar y verificar

Con Python 3.11 o posterior, desde la raíz del repositorio:

```sh
python scripts/descargar_datos.py completo
python scripts/descargar_datos.py completo --verificar
python scripts/verificar_corpus.py
```

`python scripts/descargar_datos.py` descarga solo Medium y los materiales esenciales. La base
principal queda en `data/quipus.sqlite` y la referencia moderna en `data/huanuco/quipus.sqlite`.
Las consultas verifican la instalación y los ejemplos de la guía.

## Reproducir los tres motores

```powershell
python -m pip install -e '.[dev]'
$env:OPENBLAS_NUM_THREADS = '1'
python -m pytest
python -m huaranga.run --db data/quipus.sqlite
python -m huaranga.reverse
python -m huaranga.protocol
```

Ejecuta las órdenes desde la raíz, en ese orden. Los motores posteriores leen el resultado del anterior y comprueban que el SHA-256 corresponde al mismo SQLite. NumPy y SciPy son las dependencias de ejecución. Pytest se instala con el extra de desarrollo. El navegador abre los archivos generados de forma local, sin un servicio externo.

| Motor | Método | Demo local |
| --- | --- | --- |
| Genome Engine | Alinea seis componentes de QU1001 con grupos arqueológicos. Puntúa proporciones, orden, forma de los grupos, repeticiones y color, agrupa familias conocidas y repite la búsqueda bajo un modelo nulo. | `results/genome/index.html` |
| Reverse Engineering | Preserva la estructura de las fichas en una representación intermedia. Compara reglas de una gramática aritmética y revela valores retenidos después del ajuste. | `results/genome/reverse/index.html` |
| Protocol Reverse Engineering | Compara dos bloques con anclas compartidas, admite tres disposiciones y penaliza los saltos. Busca el mismo patrón en los datos originales y en secuencias simuladas que preservan grupos y orden local. | `results/genome/protocolo/index.html` |

Los informes locales `experimentos.json` guardan la semilla, las réplicas, el SHA-256, la cobertura y los controles. Genome Engine genera un `ranking.csv` con el orden previo a la agrupación por familias. El visor incluye el sexto puesto y enlaza las fichas SVG con sus cuerdas de origen.

## Resultado principal y otros métodos

El ranking que presentamos es el de **`huaranga.motor`** (alineamiento multi-escala con los nulos N1 y N2, descrito más abajo).
Durante la hackatón el equipo exploró otros dos métodos sobre el mismo corpus; los conservamos como contraste, no como respuesta:

- **Firma del plan** (ventanas fijas de 26 colgantes, 80 % valores y 20 % color): top 5 QU0226, QU0239, QU0434, QU0114 y QU0164.
- **Genome Engine** (seis componentes del modelo, familias documentadas): top 5 QU0488, QU0168, QU0072, QU0160 y QU0098.

Sometidos a las mismas dos pruebas del motor, **ninguno de esos diez pasa N2** y solo QU0098 pasa N1 (estructura decimal genérica).
Por eso el top 5 principal es el del motor. [Contraste N1/N2 de los tres métodos](results/motor/huanuco_canonico/contraste_n2.md)

Genome Engine aporta además un resultado propio que no depende del orden de Huánuco: en la prueba aritmética, la diferencia sin guarda
recuperó 15 de 29 valores ocultos en QU0491 a partir de otras piezas de Inkawasi; fuera del archivo acertó 0 de 32 veces. MDL y el
detector aritmético simple eligieron la misma regla y empataron en los tres ensayos. [Reconstrucción y límites](docs/genome/reconstruccion.md) ·
[Uso del corpus en Genome](docs/genome/uso-del-corpus.md) · [Contraste de protocolos](docs/genome/protocolo.md)

## Reproducir la firma del plan

La búsqueda de la [sección 3 del plan](plan.md#3-firma-principal) compara ventanas
fijas de 26 colgantes y pondera 80% valores y 20% color. La ejecución publicada usa
NumPy 2.4.4, 999 permutaciones y la semilla 1549.

```sh
python -m pip install numpy==2.4.4
python scripts/analizar_corpus.py
```

El comando genera el ranking, las fichas y el contraste en `results/`. Los valores y
códigos de color originales de las cuerdas citadas se guardan en el archivo local
`data/analisis/evidencia_local.csv`.

- [Top 5 y comparación con el sexto](results/top5.md)
- [Evidencia cuerda por cuerda](results/fichas.md)
- [Validación y análisis de sensibilidad](results/validacion.md)
- [Uso del corpus con la firma del plan](docs/uso-del-corpus.md)

## Motor de alineamiento multi-escala con dos modelos nulos (`huaranga.motor`)

Usa el quipu canónico de Huánuco (23 colgantes, 3 bloques) como **consulta** y lo alinea
(Smith-Waterman local) con cada registro a escalas decimales: huaranga 1:1, pachaca 1/10,
chunka 1/100 y ×10. Así puede reconocer el mismo reparto registrado para otra unidad
administrativa. Cada hallazgo se contrasta con dos modelos nulos:

- **N1**: barajar los valores del propio quipu. Pregunta si su orden es casual (género decimal amplio).
- **N2**: modelos señuelo, con las rachas del modelo reordenadas. Pregunta si el orden *de Huánuco* encaja
  mejor que otros órdenes (protocolo específico).

```sh
python -m pip install -e ".[dev,motor]"
python -m huaranga.motor.run        # ~9 min → results/motor/huanuco_canonico/
python -m huaranga.motor.validate   # controles positivos, calibración, sensibilidad
streamlit run app/app.py            # demo interactiva (despliegue: docs/motor/despliegue.md)
```

Resultado: de 575 registros, 24 tienen p N1 ≤ 0.01 (≈6 esperados por azar). Los 3 que
sobreviven a BH en N1 **fallan en N2**: se parecen a un registro decimal genérico, no al orden
de Huánuco. Cinco pasan ambos a nivel nominal: UR144 (Pisco), AS138 (Ica), UR232 (Huacho),
UR229 (Ica) y UR280 (Incahuasi). Ninguno sobrevive a BH con ambos nulos a la vez.

- [Top 5](results/motor/huanuco_canonico/top5.md) · [Validación](results/motor/huanuco_canonico/validacion.md) ·
  [Contraste N1/N2 de los top 5 de cada método](results/motor/huanuco_canonico/contraste_n2.md)
  (`python -m huaranga.motor.crosscheck`)
- [Firma formalizada](docs/motor/firma.md) · [Uso del corpus](docs/motor/uso-del-corpus.md)

## Regenerar los datos de la demo conjunta

Una vez reproducidos los dos análisis con los comandos anteriores, ejecuta:

```sh
python -m huaranga.demo_export
```

El exportador comprueba la base SQLite y toma la evidencia de `results/genome/` y
los resultados de la firma del plan. La demo usa `results/demo-data.js` y
`results/genome-demo-data.js`. Las regeneraciones deben revisarse antes de
preparar un commit, ya que esas rutas contienen archivos versionados.

## Presentación

[presentacion/pitch-v2/index.html](presentacion/pitch-v2/index.html): abrir en Chrome o Edge (← → navegar · N notas del expositor · F pantalla completa). Once láminas para unos 5 minutos; detalles en [presentacion/pitch-v2/README.md](presentacion/pitch-v2/README.md).

## Documentación

- [Resultados y uso del corpus en Genome Engine](docs/genome/uso-del-corpus.md)
- [Plan del proyecto](plan.md)
- [Hackatón, entregables y evaluación](docs/hackaton.md)
- [Catálogo de datos, esquema y consultas](docs/datos.md)
- [Modelo de Huánuco, comparación y validación](docs/modelo-huanuco.md)
- [Fuentes históricas y técnicas](docs/fuentes.md)

## Declaración de uso de IA

| Herramienta | Uso |
|---|---|
| Claude Code | Planificación inicial (`plan.md`) y exploración de esquema. Motor `huaranga.motor` (alineamiento multi-escala, modelos nulos N1/N2, validación, SVG), demo Streamlit `app/`, tests `tests/test_motor.py` y documentos `docs/motor/`. |
| Claude Code (web) | Web del proyecto `web/`: interfaz Next.js, API FastAPI que envuelve el motor, script de sincronización `web/scripts/sync.py`, test `tests/test_web_sync.py` y despliegue en Vercel. |
| OpenAI Codex | Investigación, documentación y scripts de descarga y verificación. Revisión del plan, ranking, permutaciones, fichas y demo conjunta para el jurado. Implementación y pruebas de los tres motores, diseño de controles, representaciones intermedias, SVG y visores locales. Auditoría y reproducción de resultados. |

## Equipo

**Void** · Sebastián Raúl Barreda Bejarano · Esteban Daniel Villagarcia Campos · Fernando Alejandro Lizarraga Barrios

## Licencia

[MIT](LICENSE) para el código y la documentación de Huaranga. Las fuentes conservan sus propios
avisos y condiciones.
