# Huaranga — Hackatón Global del Quipu 2026

Huaranga compara con el corpus arqueológico los bloques de la reconstrucción de Huánuco, basada en la visita de 1549. El resultado principal es un **top 5 de piezas con evidencia cuerda por cuerda**. Genome Engine recupera operaciones aritméticas documentadas en Inkawasi y pone a prueba cuánto aporta el color al predecir valores iguales.

La pregunta principal es el nivel 2. Las búsquedas visuales y las pruebas contra el azar cubren los niveles 1 y 3.

## Datos

**Medium** es la edición de trabajo. Incluye 52.706 cuerdas y vínculos entre cuerdas padre y
subsidiarias. El conjunto local completo añade Small, Large, la ficha de Huánuco, las bases,
la guía de reconstrucción y los archivos complementarios de OKR y KBCR.

Los archivos de origen se guardan en `data/` y la demo y las evidencias se generan localmente en `results/`. Ambos directorios están excluidos de Git. El repositorio contiene código, documentación y resultados agregados. Las bases del evento requieren autorización escrita para redistribuir el corpus fuera de la hackatón. Los SQLite y CSV de origen y los artefactos que permiten recuperar fichas sustancialmente completas, incluidos JSON, NDJSON, HTML y SVG generados, deben permanecer en el entorno autorizado. La demo se ejecuta con una copia local del corpus. [Corpus Open Quipu](https://github.com/open-quipu/quipus) · [Condiciones de uso del evento](https://hackatonquipu.com/bases#seccion-8).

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

Los informes locales `experimentos.json` guardan la semilla, las réplicas, el SHA-256, la cobertura y los controles. El visor principal incluye el sexto puesto para explicar el corte. Las fichas enlazan la evidencia con sus cuerdas de origen.

## Ranking vigente y alcance de la evidencia

El top 5 de Genome Engine es **QU0488, QU0168, QU0072, QU0160 y QU0098**. Es una priorización para revisión arqueológica. El experimento de protocolos recuperó tres de esas cinco piezas. Su quinto puesto obtuvo `p ajustado = 1,000` con cada uno de los tres modelos nulos y el corte fue sensible a los pesos. Por ello se conserva la priorización original. [Uso del corpus y ranking](docs/genome/uso-del-corpus.md) · [Contraste de protocolos](docs/genome/protocolo.md).

En la prueba aritmética, la diferencia sin guarda recuperó 15 de 29 valores ocultos en QU0491 a partir de otras piezas de Inkawasi. Fuera del archivo, acertó 0 de 32 veces que se aplicó. MDL y el detector aritmético simple eligieron la misma regla y empataron en los tres ensayos. [Reconstrucción y límites](docs/genome/reconstruccion.md).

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
| OpenAI Codex | Investigación de fuentes, documentación y scripts de descarga y verificación. Implementación y pruebas de los tres motores, comparación de resultados, diseño de controles, representaciones intermedias, SVG y visores locales. Auditoría del repositorio y reproducción del avance. |

## Licencia

[MIT](LICENSE) para el código y la documentación de Huaranga. Las fuentes conservan sus propios
avisos y condiciones.
