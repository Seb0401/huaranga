# Validación — Quipu de Huánuco — modelo canónico (4 huarangas)

## 1. Controles positivos

Versiones sintéticas del modelo. Deben detectarse (p bajo) y superar al mejor registro real.

| control                                                     |   norm | escala          |   exactas |   p_N1 |   p_N2 | supera_al_mejor_real   |
|:------------------------------------------------------------|-------:|:----------------|----------:|-------:|-------:|:-----------------------|
| 1:1 limpio                                                  |  1     | 1:1 (huarangas) |        23 |  0.001 |  0.001 | True                   |
| 1/10 limpio (pachaca)                                       |  1     | 1/10 (pachacas) |        23 |  0.001 |  0.001 | True                   |
| 1/10 + 20 % ruido                                           |  0.871 | 1/10 (pachacas) |        20 |  0.001 |  0.001 | True                   |
| 1/10 + 20 % ruido + 15 % sin dato                           |  0.663 | 1/10 (pachacas) |        16 |  0.001 |  0.001 | True                   |
| 1/10 + 40 % ruido + 20 % sin dato                           |  0.485 | 1/10 (pachacas) |        11 |  0.001 |  0.001 | True                   |
| 1/10 + 20 % ruido incrustado en QU0413/KH0428 (395 cuerdas) |  0.955 | 1/10 (pachacas) |        22 |  0.001 |  0.001 | True                   |

## 2. Control negativo (calibración del modelo nulo)

60 registros reales con valores barajados. Si el nulo está bien calibrado, ≈5 % deben dar p ≤ 0.05.

- N1 — tasa p ≤ 0.05: **5.0%** · p ≤ 0.01: 1.7% · mediana p: 0.66
- N2 — tasa p ≤ 0.05: **3.3%**

N2 sobre 40 registros reales sin señal (p N1 > 0.5): tasa p ≤ 0.05 = **0.0%**, mediana p = 0.64.

## 3. Sensibilidad del top 5 a los pesos

Conjunto de candidatos fijo (p N1 ≤ 0.01); se reordena con cada variante. Jaccard = 1 significa el mismo top 5.

| variante             |   jaccard_top5 | top5                                                                      |
|:---------------------|---------------:|:--------------------------------------------------------------------------|
| sin pares            |              1 | QU0368/KH0384, QU0451/KH0466, QU0150/KH0154, QU0454/KH0469, QU0504/KH0519 |
| sin color            |              1 | QU0368/KH0384, QU0150/KH0154, QU0454/KH0469, QU0504/KH0519, QU0451/KH0466 |
| sin límites de grupo |              1 | QU0368/KH0384, QU0150/KH0154, QU0454/KH0469, QU0451/KH0466, QU0504/KH0519 |
| tolerancia 10 %      |              1 | QU0368/KH0384, QU0454/KH0469, QU0150/KH0154, QU0451/KH0466, QU0504/KH0519 |
| tolerancia 40 %      |              1 | QU0368/KH0384, QU0150/KH0154, QU0451/KH0466, QU0454/KH0469, QU0504/KH0519 |
| exacta ×2/3          |              1 | QU0368/KH0384, QU0150/KH0154, QU0451/KH0466, QU0454/KH0469, QU0504/KH0519 |
| saltos más caros     |              1 | QU0368/KH0384, QU0150/KH0154, QU0451/KH0466, QU0454/KH0469, QU0504/KH0519 |
