# Huaranga — Hackatón Global del Quipu 2026

Huaranga busca quipus arqueológicos con estructuras compatibles con el modelo de Huánuco,
una reconstrucción moderna basada en la visita de 1549. El proyecto propone justificar cada
candidato con evidencia cuerda por cuerda y contrastar las coincidencias con controles.

- **Pregunta principal:** Nivel 2 (secundarias: 1 y 3)
- **Plan del proyecto:** [plan.md](plan.md)

## Datos

**Medium** es la edición de trabajo. Incluye 52.706 cuerdas y vínculos entre cuerdas padre y
subsidiarias. El conjunto local completo añade Small, Large, la ficha de Huánuco, las bases,
la guía de reconstrucción y los archivos complementarios de OKR y KBCR.

Los archivos se descargan desde sus fuentes a `data/`, que está excluida de Git.
Consulta las [condiciones de uso del evento](https://hackatonquipu.com/bases#seccion-8).

## Descargar y verificar

Con Python 3.11 o posterior, desde la raíz del repositorio:

```sh
python scripts/descargar_datos.py completo
python scripts/descargar_datos.py completo --verificar
python scripts/verificar_corpus.py
```

`python scripts/descargar_datos.py` descarga solo Medium y los materiales esenciales. La base
principal queda en `data/quipus.sqlite` y la referencia moderna en `data/huanuco/quipus.sqlite`.
Las consultas verifican la instalación y los ejemplos de la guía. El buscador está especificado
en el plan.

## Documentación

- [Hackatón, entregables y evaluación](docs/hackaton.md)
- [Catálogo de datos, esquema y consultas](docs/datos.md)
- [Modelo de Huánuco, comparación y validación](docs/modelo-huanuco.md)
- [Fuentes históricas y técnicas](docs/fuentes.md)

## Declaración de uso de IA

| Herramienta | Uso |
|---|---|
| Claude Code | Planificación inicial (`plan.md`), exploración de esquema |
| OpenAI Codex | Investigación web, catálogo, documentación de datos y del reto, scripts de descarga y verificación, revisión del plan y auditoría de cobertura |

## Licencia

[MIT](LICENSE) para el código y la documentación de Huaranga. Las fuentes conservan sus propios
avisos y condiciones.
