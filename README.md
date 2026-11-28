# Huaranga — Hackatón Global del Quipu 2026

Huaranga compara con el corpus arqueológico los bloques de la reconstrucción de Huánuco, basada en la visita de 1549. El resultado principal es un **top 5 de piezas con evidencia cuerda por cuerda**. Genome Engine recupera operaciones aritméticas documentadas en Inkawasi y pone a prueba cuánto aporta el color al predecir valores iguales.

La pregunta principal es el nivel 2. Las búsquedas visuales y las pruebas contra el azar cubren los niveles 1 y 3.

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

## Ranking vigente y alcance de la evidencia

El top 5 de Genome Engine es **QU0488, QU0168, QU0072, QU0160 y QU0098**. Es una priorización para revisión arqueológica. El experimento de protocolos recuperó tres de esas cinco piezas. Su quinto puesto obtuvo `p ajustado = 1,000` con cada uno de los tres modelos nulos y el corte fue sensible a los pesos. Por ello se conserva la priorización original. [Uso del corpus y ranking](docs/genome/uso-del-corpus.md) · [Contraste de protocolos](docs/genome/protocolo.md).

En la prueba aritmética, la diferencia sin guarda recuperó 15 de 29 valores ocultos en QU0491 a partir de otras piezas de Inkawasi. Fuera del archivo, acertó 0 de 32 veces que se aplicó. MDL y el detector aritmético simple eligieron la misma regla y empataron en los tres ensayos. [Reconstrucción y límites](docs/genome/reconstruccion.md).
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

## Regenerar los datos de la demo conjunta

Una vez reproducidos los dos análisis con los comandos anteriores, ejecuta:

```sh
python -m huaranga.demo_export
```

El exportador comprueba la base SQLite y toma la evidencia de `results/genome/` y
los resultados de la firma del plan. La demo usa `results/demo-data.js` y
`results/genome-demo-data.js`. Las regeneraciones deben revisarse antes de
preparar un commit, ya que esas rutas contienen archivos versionados.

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
| Claude Code | Planificación inicial (`plan.md`), exploración de esquema |
| OpenAI Codex | Investigación, documentación y scripts de descarga y verificación. Revisión del plan, ranking, permutaciones, fichas y demo conjunta para el jurado. Implementación y pruebas de los tres motores, diseño de controles, representaciones intermedias, SVG y visores locales. Auditoría y reproducción de resultados. |

## Licencia

[MIT](LICENSE) para el código y la documentación de Huaranga. Las fuentes conservan sus propios
avisos y condiciones.
