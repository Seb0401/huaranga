# Firma del género "Quipu de Huánuco" — formalización

Este documento traduce el modelo etnohistórico (A. Rojas, Quipu de Huánuco, 1549) a reglas
computables. Cada regla trae su **justificación**, su **implementación** y sus **límites**.

## 0. El modelo como quipu consulta

Fuente: visita de 1549 a los chupachos (Huánuco), 4 huarangas. La presentación reconstruye
un quipu de **23 colgantes en 3 bloques** (`src/huaranga/protocol.py`):

| Bloque | Cuerdas | Valores | Suma | Lectura |
|---|---|---|---|---|
| A · Estatal I | 6 | 400 400 · 150 150 · 200 200 | 1500 | Cuzco (800), yanaconas (300), mitmas (400) |
| B · Categorías | 15 | 120 60 120 60 · 400 40 · 240 · 40 40 40 60 · 40 · 40 40 40 | 1380* | 6 categorías: extractores, tejedores, pastores, productores, cazadores, artesanos |
| C · Guerra y local | 2 | 500 500 | 1000 | soldados y hamaqueros / servicio local |

\* La lámina declara 1500 para el bloque B; el dibujo suma 1380. **Discrepancia abierta**
(preguntada a mentores). Total dibujado 3880, total declarado 4000 = 4 huarangas.

Se incluye también la versión 1549 completa (`huanuco_1549`): subsidiarias de 10 y 20 en los
yanaconas y un bloque local de tambo (68, 40, 40).

## 1. Hipótesis central: invariancia de escala decimal

**Justificación.** La administración inca era decimal: chunka (10), pachaca (100),
huaranga (1000), hunu (10 000). El quipu de Huánuco reparte **4 huarangas** entre servicios.
Un registro del *mismo género* hecho para otra unidad (p. ej. 4 pachacas) tendría la misma
forma con valores 10 veces menores: 40 40 15 15 20 20 | 12 6 12 6 40 4 24 …

**Implementación.** Cada registro se compara a las escalas 1:1, 1/10, 1/100 y ×10, y se
conserva la mejor (`align.SCALES`). El modelo nulo repite esta búsqueda, así que probar
4 escalas no infla la significancia.

**Límite.** A 1/100 el modelo no es representable con enteros (40/100 = 0.4), así que esa
escala solo puede capturar fragmentos (test `test_escala_chunka_pierde_informacion`).

## 2. Reglas de la firma (puntuación por cuerda)

| Regla | Peso por defecto | Justificación etnohistórica |
|---|---|---|
| Valor escalado idéntico | +3 | El reparto asigna cantidades precisas de tributarios |
| Valor dentro de ±25 % | +1 | Ajustes locales ("unas veces 60, otras 40 y 50" — sal) |
| Valor registrado distinto | −1 | |
| Sin dato (`no_knots`…) | 0 | **Vacío ≠ cero**: no se premia ni castiga lo que no se observó |
| Par igual adyacente reproducido | +2 | Servicios duales: albañiles/agricultores, yanaconas de dos señores, mitmas a dos destinos, soldados/local |
| Par esperado no reproducido | −0.5 | |
| Relación de color con la cuerda anterior coincide | ±0.5 | Bloques de color = categorías (blanco/marrón claro alternan entre categorías del bloque B) |
| Ambos abren grupo | +1 | Los bloques A/B/C se separan físicamente |
| Solo uno abre grupo | −0.5 | |
| Saltar una cuerda (modelo o corpus) | −2 | Permite cuerdas añadidas/perdidas sin romper el alineamiento |

El alineamiento es **local** (Smith-Waterman): un quipu puede contener el patrón en una
parte de sus cuerdas, o reproducir solo un bloque. Puntaje normalizado = puntaje /
puntaje del modelo contra sí mismo (1.0 = reproducción completa).

## 3. Evidencia complementaria: contabilidad explícita

`sums.py` detecta sumas explícitas (subsidiarias → madre, grupo → cuerda, tramo → cuerda
superior T). El modelo de Huánuco tiene totales implícitos (800, 300, 1500, 4000); un quipu
del corpus que los haga explícitos es un registro contable jerárquico, lo que refuerza la
lectura de "planificación". No entra en el puntaje principal: se reporta aparte.

## 4. ¿Por qué no es casualidad? (nivel 3)

- **Modelo nulo N1**: barajar los valores del mismo registro (conserva cuerdas, colores,
  grupos y vacíos). Mide si el **orden** de los valores reproduce el protocolo.
- Valor p empírico con 199 permutaciones para todo el corpus y 9 999 para los 30 mejores.
- Corrección de Benjamini-Hochberg por probar ~575 registros.
- **Controles**: sintéticos del modelo (deben detectarse), registros barajados (deben dar
  ≈5 % de p ≤ 0.05) y sensibilidad del top 5 a cada peso. Ver `results/*/validacion.md`.

## 5. Qué NO afirmamos

- Que un candidato registre los mismos servicios de Huánuco: afirmamos que comparte la
  **forma** de un reparto (valores, pares, bloques) más de lo que explicaría el azar.
- El color se usa solo de forma relacional; los nombres de color OKR no se traducen a
  significados.
