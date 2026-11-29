# Uso del corpus

Entregable obligatorio n.º 5 (bases §11). Cifras generadas por `python -m huaranga.motor.run`
y `python -m huaranga.motor.validate` (semillas 2026 y 7); se regeneran de forma determinista.

## Qué datos usamos

- **Open Quipu, edición Medium** (`quipus.sqlite`, sha256 `68e521b04b7e…`, ver
  `results/huanuco_canonico/meta.json`): 600 entradas QU, 52 706 cuerdas.
- Large y Small **no** se usaron (Small no tiene jerarquía; Large no fue necesario).
- El corpus no se redistribuye: el código lo descarga de github.com/open-quipu/quipus.

## Cómo filtramos y muestreamos

| Paso | Registros |
|---|---|
| Entradas QU | 600 |
| Registros (QU, ficha KH) con cuerdas | 588 |
| Con ≥ 4 colgantes de nivel 1 → **evaluados** | **575** |
| Excluidos por tener < 4 colgantes | 13 |

- Unidad de análisis: **(quipu_id, record_index)**; nunca se mezclan fichas KH de un mismo QU.
- Secuencia analizada: colgantes de nivel 1 en `recorded_order`; grupos por `okr_group_id`.
- **Vacío ≠ cero:** 16 811 cuerdas `no_knots` (+134 omitidas o inválidas) se tratan como sin dato:
  ni suman ni restan en el alineamiento y se mantienen fijas en las permutaciones.
- Colores: `color_pattern` comparado solo de forma relacional (igual o distinto a la cuerda anterior).
- Sin muestreo: se evalúa **todo** el corpus; no se eligieron quipus a mano.
- Verificación del cargador contra la guía oficial: KH0002 = 31 cuerdas (14/16/1), cuerda #2 = 39
  con hijas 2 y 1, cuerdas T en #7 y #14 (`tests/test_engine.py`).

## Qué evidencias obtuvimos

### 1. Hay señal en el corpus, pero es sobre todo genérica

- 24 registros con p N1 ≤ 0.01 frente a ~6 esperados por azar (≈4 veces más).
- **3 sobreviven a Benjamini-Hochberg en N1** (AS066, AS090, PE034): son registros con
  estructura de reparto decimal (valores redondos y repeticiones)…
- …pero **ninguno de los 3 pasa N2** (p 0.14–0.35): su parecido no depende del *orden* de
  Huánuco. Un análisis con un solo nulo los habría reportado como hallazgos.

### 2. Cinco registros pasan ambos nulos (a nivel nominal)

| # | Registro | Procedencia | Escala | Puntaje | Exactas | p N1 | p N2 |
|---|---|---|---|---|---|---|---|
| 1 | QU0368/KH0384 (UR144) | Valle de Pisco | 1/10 pachacas | 0.361 | 10 | 0.0039 | 0.015 |
| 2 | QU0150/KH0154 (UR1138/AS138) | Ica | 1:1 huarangas | 0.173 | 3 | 0.0014 | 0.034 |
| 3 | QU0454/KH0469 (UR232) | Huacho | 1/100 chunkas | 0.139 | 4 | 0.0055 | 0.044 |
| 4 | QU0451/KH0466 (UR229) | Ica | 1/10 pachacas | 0.124 | 1 | 0.0008 | 0.0027 |
| 5 | QU0504/KH0519 (UR280) | Incahuasi | 1/10 pachacas | 0.109 | 2 | 0.0039 | 0.023 |

**UR144** es el candidato más fuerte: sus colgantes #25–#41 reproducen la segunda mitad del
bloque de categorías a escala pachaca: `4 4 4 6 4 4 4 4` ↔ `40 40 40 60 40 40 40 40`
(productores con la coca en 60, cazadores, artesanos), con 10 coincidencias exactas.

**Límite honesto:** ninguno sobrevive a la corrección por comparaciones múltiples con ambos
nulos a la vez (`q_both`). Con este corpus y este modelo, la afirmación defendible es:
*"5 candidatos priorizados para revisión arqueológica"*, no *"5 quipus de Huánuco confirmados"*.

### 3. El detector funciona cuando hay algo que encontrar

`results/huanuco_canonico/validacion.md`:
- 6/6 controles positivos detectados con p ≤ 0.001 en N1 y N2 (1:1, 1/10, con 20–40 % de ruido,
  con 15–20 % de datos ausentes e incrustado en un quipu real de 395 cuerdas).
- Calibración: registros barajados → 5,0 % con p N1 ≤ 0.05 y 3,3 % con p N2 ≤ 0.05 (esperado 5 %).
- N2 en registros reales sin señal: 0 % con p ≤ 0.05 (conservador).
- Sensibilidad: el top 5 se mantiene con las 7 variantes de pesos (Jaccard = 1). Ojo: el nivel
  de evidencia se mantiene fijo y solo se reordena dentro de él; como el nivel 3 tiene
  exactamente 5 miembros, esta prueba mide solo estabilidad del orden.
