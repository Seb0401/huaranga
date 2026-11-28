# Huaranga — Hackatón Global del Quipu 2026

**El Quipu de Huánuco (1549) como consulta sobre el corpus Open Quipu.**
Para cada uno de los ~575 registros del corpus, Huaranga responde: *¿qué parte del protocolo
de Huánuco reproduce, a qué escala administrativa decimal, y con qué probabilidad sería
casualidad?*

- **Pregunta principal:** Nivel 2 — los 5 quipus que mejor representan el género del modelo.
- **Secundarias:** Nivel 1 (ranking completo) y Nivel 3 (modelo nulo, controles, sensibilidad).
- Plan: [plan.md](plan.md) · Firma formalizada: [docs/firma.md](docs/firma.md) ·
  Uso del corpus: [docs/uso-del-corpus.md](docs/uso-del-corpus.md)

## Idea en una línea

Huánuco reparte **4 huarangas** (≈4000 tributarios). Un registro del mismo género hecho para
4 *pachacas* tendría la misma **forma** con valores 10 veces menores. Por eso buscamos la
forma —valores a escala decimal, pares iguales, bloques de color y grupos— con alineamiento
local, y probamos cada hallazgo contra un modelo nulo.

## Reproducción

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   Linux/Mac: source .venv/bin/activate
pip install -e ".[dev]"        # en la nube basta requirements.txt

# Datos: edición Medium de Open Quipu (no se redistribuye en este repo).
# Si data/quipus.sqlite no existe, se descarga de github.com/open-quipu/quipus.
python -m huaranga.run            # ranking + top 5   → results/huanuco_canonico/
python -m huaranga.validate       # controles y sensibilidad → results/huanuco_canonico/validacion.md
python -m pytest                  # tests (incluye KH0002 = 31 cuerdas, como la guía oficial)
streamlit run app/app.py          # demo
```

Los resultados son deterministas (semilla fija en `meta.json`, junto con el SHA-256 de la base).

## Estructura

| Módulo | Qué hace |
|---|---|
| `src/huaranga/load.py` | Carga registros (QU, ficha KH), árbol de cuerdas; vacío ≠ cero |
| `src/huaranga/protocol.py` | Modelo de Huánuco (canónico y 1549) como quipu consulta |
| `src/huaranga/align.py` | Alineamiento local vectorizado multi-escala con traza cuerda ↔ servicio |
| `src/huaranga/sums.py` | Grafo de relaciones de suma (contabilidad explícita) |
| `src/huaranga/nulls.py` | Modelo nulo por permutación, valor p, Benjamini-Hochberg |
| `src/huaranga/run.py` | Pipeline: ranking, top 5, fichas |
| `src/huaranga/validate.py` | Controles positivos, calibración, sensibilidad |
| `src/huaranga/draw.py` | Dibujo SVG del quipu con el alineamiento |
| `app/app.py` | Demo Streamlit (despliegue: [docs/despliegue.md](docs/despliegue.md)) |

## Declaración de uso de IA

| Herramienta | Uso |
|---|---|
| Claude Code (Anthropic) | Plan inicial; exploración del esquema; primera versión del motor (`load`, `align`, `sums`, `nulls`, `run`), validación, dibujo SVG, demo y tests; borrador de `docs/firma.md`. El equipo revisó, ejecutó y ajustó cada módulo y puede explicarlo. |

## Datos y licencias

Datos: [Open Quipu](https://github.com/open-quipu/quipus), edición Medium, derivada de Open Khipu
Repository 2.1.0 (DOI [10.5281/zenodo.18025748](https://doi.org/10.5281/zenodo.18025748)).
Modelo etnohistórico: Alejo Rojas. Código: MIT.
