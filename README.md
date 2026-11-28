# Huaranga — Hackatón Global del Quipu 2026

Huaranga compara con el corpus arqueológico los bloques de la reconstrucción de Huánuco, basada en la visita de 1549. El resultado principal es un **top 5 de piezas con evidencia cuerda por cuerda**. Genome Engine recupera operaciones aritméticas documentadas en Inkawasi y pone a prueba cuánto aporta el color al predecir valores iguales.

La pregunta principal es el nivel 2. Las búsquedas visuales y las pruebas contra el azar cubren los niveles 1 y 3.

## Demo para el jurado

Abre [demo/index.html](demo/index.html) en un navegador desde la copia clonada.
La demo funciona sin servidor ni conexión y usa los resultados de la firma de ventanas
fijas del plan. Explora las 26 posiciones de cada candidato, compara los puestos quinto y
sexto y permite consultar cualquiera de las 999 réplicas.

## Datos

**Medium** es la edición de trabajo. Incluye 52.706 cuerdas y vínculos entre cuerdas padre y
subsidiarias. El conjunto local completo añade Small, Large, la ficha de Huánuco, las bases,
la guía de reconstrucción y los archivos complementarios de OKR y KBCR.

Los archivos de origen se guardan en `data/` y los resultados con cuerdas originales se generan
en `results/genome/`. Ambos directorios están excluidos de Git. [Corpus Open Quipu](https://github.com/open-quipu/quipus) · [Condiciones de uso del evento](https://hackatonquipu.com/bases#seccion-8).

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

## Reproducir Genome Engine

```powershell
python -m pip install -e '.[dev]'
$env:OPENBLAS_NUM_THREADS = '1'
python -m pytest
python -m huaranga.run --db data/quipus.sqlite
```

Abre `results/genome/index.html` en el navegador. La tabla incluye el sexto puesto para explicar el corte del ranking. Cada ficha contiene una reconstrucción SVG, la distribución nula y enlaces a los identificadores de las cuerdas. `ranking.csv` conserva el orden antes de agrupar piezas relacionadas. `experimentos.json` registra la semilla, el SHA-256 de la base, los controles y las pruebas de sensibilidad.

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
| OpenAI Codex | Investigación, documentación del corpus y del reto, scripts de descarga y verificación, revisión del plan y auditoría de cobertura. En la firma del plan, implementación del ranking, permutaciones, fichas, demo para el jurado y revisión de resultados. En Genome Engine, alineamiento con Huánuco, validación estadística y predictiva, pruebas, SVG y demo local. |

## Licencia

[MIT](LICENSE) para el código y la documentación de Huaranga. Las fuentes conservan sus propios
avisos y condiciones.
