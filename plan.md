# Plan — Hackatón Global del Quipu 2026

> **Proyecto:** *Huaranga* — un buscador que trata el Quipu de Huánuco (1549) como **consulta** y devuelve, para cada quipu del corpus, **qué parte del protocolo reproduce, a qué escala administrativa, y con qué probabilidad sería casualidad**.
>
> **Principio rector:** nuestra ventaja competitiva es la **calidad del descubrimiento**, no la interfaz. Cada afirmación del sistema debe venir con su evidencia (cuerdas concretas) y su control (modelo nulo).

---

## 1. Pregunta declarada

| | Nivel | Rol en el proyecto |
|---|---|---|
| **Principal** | **2** — Los 5 quipus que mejor representan el género del modelo y sus evidencias | Entregable central: top 5 con fichas de evidencia |
| Secundaria | 1 — Qué quipus son compatibles con el modelo | Sale gratis: el ranking completo de 583 quipus |
| Secundaria | 3 — Demostrar que no es coincidencia | Nuestro diferencial: modelos nulos + control positivo |

**Por qué nivel 2:** "Resultados y respuesta" vale 35 pts y es el primer desempate. Nivel 2 obliga a resolver bien el 1 (firma) y el 3 (validación), así que competimos en los tres.

---

## 2. La idea innovadora (lo que nos diferencia)

La mayoría de equipos buscará "cuerdas con valores 400, 150, 200…". Eso falla: en el corpus los valores más frecuentes son 1–10 y solo ~92 quipus contienen algún valor del protocolo, casi siempre por azar. Nuestra propuesta tiene **tres ideas**:

### Idea 1 — Invariancia de escala decimal (hipótesis etnohistórica)
Huánuco tenía **4 huarangas ≈ 4000 tributarios**, y el protocolo suma exactamente **4000**. El género "planificación estatal de reparto laboral" no es una lista de números fijos: es un **reparto de una unidad decimal** (pachaca = 100, huaranga = 1000, hunu = 10 000) en categorías.
→ Un quipu del mismo género a nivel de *pachaca* tendría la **misma forma** con totales ~100, y no compartiría ni un solo valor con Huánuco.
→ Buscamos la **forma** (proporciones, jerarquía de sumas, pares) en varias escalas, no los valores literales. *Esto es coherencia etnohistórica (25 pts) convertida en algoritmo.*

### Idea 2 — El protocolo como "quipu consulta" y alineamiento estructural
Codificamos el protocolo de Huánuco (servicios → categorías → sumas → total; Estatal / 6 categorías / Local) como un **árbol de valores**. Para cada quipu del corpus extraemos su **grafo de relaciones de suma** (qué cuerdas/grupos suman a qué otras) y lo **alineamos** contra el árbol consulta.
El resultado no es un número opaco: es un **mapa cuerda ↔ servicio** ("la cuerda #7 = 'Mineros de oro'; el grupo #8–#13 suma a #14 como 'Productores' → 180").

### Idea 3 — Ficha de evidencia "lista para arqueólogo"
Cada candidato trae: dibujo reconstruido (según la guía oficial), relaciones de suma resaltadas, el mapa de alineamiento, qué partes del modelo **no** cumple, calidad de datos (`no_knots`, `omitted_knots`) y su **valor p**. Esto responde directamente al resultado esperado de la sección 19 de las bases: *"candidatos priorizados con evidencia para un arqueólogo, y demostración de que el hallazgo no es casualidad"*.

---

## 3. Datos

| Edición | Archivo local | Uso |
|---|---|---|
| **Medium** | `quipus.sqlite` | **Base principal.** 600 quipus, 52 706 cuerdas, todos los niveles, `parent_cord_id`, `value_status`, `color_status`, grupos |
| Large | `quipus_large.sqlite` | Puntual: tipos de nudo, longitudes, colores Ascher (`accepted_knot`, `okr_*`) si hacen falta para desempatar candidatos |
| Small | `quipus_small.sqlite` | No se usa (solo nivel 1, sin jerarquía) |

⚠️ **Los `.sqlite` y PDFs no se suben al repo** (bases §8: prohibido redistribuir). Están en `.gitignore`. Cada integrante los coloca en `data/` localmente.

### Hallazgos de la exploración inicial (verificar en el kickoff)
- 583 de 600 quipus tienen cuerdas; mediana muy variable (2 a 1831 cuerdas).
- `value_status`: 35 761 `available`, **16 811 `no_knots`** → *vacío ≠ cero*, crítico.
- Solo **9 %** de las cuerdas madre son igual a la suma de sus hijas → la suma madre/hija **no** es la relación dominante.
- **190 grupos** cuya suma aparece como otra cuerda, en **95 quipus** → las sumas de **grupo** sí son una señal fuerte.
- 271 cuerdas con clasificación **T** (salen hacia arriba; candidatas a cuerdas de total), 195 con valor.
- 193 registros con 15–40 cuerdas de nivel 1 (rango del protocolo: 23–24 servicios).
- Niveles negativos (-1, -2, -3) existen: investigar qué representan antes de usarlos.
- Un `quipu_id` puede agrupar varias fichas KH → trabajar siempre por `(quipu_id, record_index)`.

---

## 4. Formalización de la firma (Etapa 1)

Cada regla debe estar escrita en `docs/firma.md` con su **justificación etnohistórica** y su **implementación**. Puntuación por dimensión, en [0, 1]:

| Dimensión | Regla | Justificación (protocolo Huánuco) |
|---|---|---|
| **S1 Jerarquía de sumas** | Nº y profundidad de relaciones de suma (grupo→cuerda, hijas→madre, suma de sumas) | Servicios → categorías → subtotales → total (3–4 niveles) |
| **S2 Pares** | Cuerdas adyacentes de igual valor que suman a otra | 400+400=800, 150+150=300, 200+200=400 |
| **S3 Redondez decimal** | Proporción de valores múltiplos de 10 / 20 / 40, **ajustada por escala** | Toda asignación es múltiplo de 10; base 40 frecuente |
| **S4 Total decimal** | El total (o la cuerda T) ≈ k × 10ⁿ (100, 1000, 4000…) | 4 huarangas = 4000 |
| **S5 Partición Estatal / Local** | El total se divide en bloques mayores (1500 / 2000 / 500) | Servicio estatal vs local |
| **S6 Estructura** | Nº de cuerdas de nivel 1 y nº de grupos cerca de ~23 / ~8 | Tamaño del protocolo |
| **S7 Color** | Homogeneidad de color dentro de grupo, cambio en límites de grupo | Categorías como unidades |
| **S8 Calidad del dato** | Penaliza/declara cuerdas `no_knots`, `omitted_knots` en posiciones clave | Transparencia |

**Puntuación final:** combinación ponderada **declarada y ajustable** en la demo (el jurado puede mover pesos y ver si el top 5 se mantiene → robustez visible).

---

## 5. Validación (Etapa 3 — nuestro diferencial)

1. **Modelos nulos** (≥ 1 000 réplicas por quipu):
   - N1: permutar valores dentro del quipu (conserva distribución, rompe posiciones).
   - N2: permutar asignación de grupos / padres (conserva valores, rompe estructura).
   - N3: quipus sintéticos con la distribución de valores del corpus.
   → **valor p empírico** por quipu y por dimensión.
2. **Corrección por comparaciones múltiples** (Benjamini–Hochberg, 583 tests).
3. **Control positivo:** generar un "Huánuco sintético" desde el protocolo (y versiones a escala pachaca, con ruido y cuerdas faltantes) → insertarlo en el corpus → el detector debe ponerlo en el top. Medir sensibilidad vs ruido.
4. **Control negativo:** quipus claramente de otro género (p. ej. sin sumas, calendáricos si existen) deben quedar abajo.
5. **Análisis de sensibilidad:** quitar una regla a la vez / variar pesos → ¿estabilidad del top 5? (Jaccard del top 5).
6. **Revisión humana** de los top 10 con la guía de reconstrucción: ¿tiene sentido como reparto laboral?

---

## 6. Arquitectura

```
quipu-hackathon/
├── data/                  # .sqlite locales (gitignored)
├── src/huaranga/
│   ├── load.py            # lectura SQLite, árbol de cuerdas por (quipu_id, record_index)
│   ├── sums.py            # extracción del grafo de relaciones de suma
│   ├── signature.py       # dimensiones S1–S8
│   ├── protocol.py        # protocolo Huánuco como árbol consulta (+ escalado)
│   ├── align.py           # alineamiento consulta ↔ quipu
│   ├── nulls.py           # modelos nulos, valores p, BH
│   └── draw.py            # dibujo SVG del quipu (estilo guía oficial)
├── app/                   # demo Streamlit
├── notebooks/             # exploración
├── results/               # ranking.csv, top5.md, fichas/
├── docs/                  # firma.md, uso-del-corpus.md, validacion.md
├── tests/                 # KH0002 debe dar 31 cuerdas (14/16/1)
└── README.md              # reproducción + declaración de uso de IA
```

**Stack:** Python 3.11, `sqlite3`, `pandas`, `numpy`, `networkx`, `streamlit`, `plotly`/SVG. Todo reproducible con un comando: `python -m huaranga.run --db data/quipus.sqlite`.

---

## 7. Equipo (3, multidisciplinario, todos programan)

Cada persona es **dueña** de un módulo y de un criterio del jurado, pero todos programan.

| Persona | Módulos | Criterio del jurado que defiende |
|---|---|---|
| **P1 — Modelo** | `protocol.py`, `signature.py`, `docs/firma.md` | Coherencia etnohistórica (25) |
| **P2 — Motor** | `load.py`, `sums.py`, `align.py`, tests | Solución computacional (25) |
| **P3 — Validación y demo** | `nulls.py`, `draw.py`, `app/`, `docs/validacion.md` | Validación y transparencia (15) |
| **Todos** | Top 5, fichas, pitch | Resultados (35) |

**Reglas de trabajo:** ramas por persona → PR a `main`; nada de código antes del kickoff; cada uno debe poder explicar cualquier módulo (bases §9).

---

## 8. Cronograma

| Cuándo | Meta | Responsable |
|---|---|---|
| **Vie 21:00–23:00** | Repo listo, datos cargados, test KH0002 = 31 cuerdas ✅. Protocolo codificado como árbol. Firma v1 escrita en `docs/firma.md` | Todos |
| **Vie 22:00** Checkpoint 1 | Validar con mentores la hipótesis de **invariancia de escala** y la firma | P1 |
| **Sáb 09:20–11:00** | `sums.py` (grafo de sumas) + S1–S6 → primer ranking | P2, P1 |
| **Sáb 11:00** Checkpoint 2 | Mostrar primer ranking + primeros falsos positivos | Todos |
| **Sáb 14:00–18:00** | Alineamiento, modelos nulos, control positivo, dibujo SVG, demo | P2, P3 |
| **Sáb 18:00** Checkpoint 3 | Top 5 provisional con valores p | Todos |
| **Sáb 20:00–noche** | Fichas top 5, sensibilidad, `uso-del-corpus.md`, slides | Todos |
| **Dom 08:00–09:00** | README, declaración IA, deploy demo (Streamlit Cloud), **video demo si remoto** | P3 |
| **Dom 09:15** | 🔒 **CIERRE** — repo público, uso del corpus, slides | — |
| **Dom 10:00** | Pitch (preparar versión de 3 y de 5 min — las bases se contradicen) | P1 + todos |

---

## 9. Entregables (checklist)

- [ ] Repo **público** con licencia MIT (cambiar visibilidad antes de 09:15 del domingo)
- [ ] README: instalación, reproducción en 1 comando, **declaración de uso de IA** por módulo
- [ ] Demo desplegada (URL) + respaldo local
- [ ] `results/top5.md` con fichas de evidencia
- [ ] `docs/uso-del-corpus.md`: qué quipus, filtros (registros con datos, `no_knots`), muestreo, evidencias
- [ ] Slides con enlace abierto
- [ ] Pregunta respondida: nivel 2 principal, 1 y 3 secundarias
- [ ] Video demo (si alguien es remoto)

---

## 10. Guion del pitch (borrador)

1. **Problema (30 s):** buscar números es inútil — el corpus está lleno de coincidencias.
2. **Idea (60 s):** el quipu de Huánuco es un reparto de **4 huarangas**; buscamos esa *forma* a cualquier escala decimal.
3. **Demo (90 s):** ranking → ficha del #1 → mapa cuerda ↔ servicio → valor p.
4. **Prueba (60 s):** control positivo encontrado, nulos, top 5 estable al mover pesos.
5. **Límites (30 s):** qué no podemos afirmar (datos faltantes, género ≠ contenido idéntico).

---

## 11. Riesgos

| Riesgo | Mitigación |
|---|---|
| Ningún quipu se parece mucho | Es un resultado válido si está bien validado; reportar los "más cercanos" con honestidad |
| Explosión combinatoria buscando sumas | Restringir a grupos/segmentos contiguos y relaciones madre-hija; límite de tamaño |
| Confundir vacío con cero | Usar SQLite (no CSV), tratar `NULL` y `no_knots` explícitamente; test |
| Sobreajuste al protocolo | Pesos declarados, análisis de sensibilidad, control negativo |
| Demo cae en el pitch | Respaldo local + capturas + video |

---

## 12. Preguntas para los mentores / kickoff

- ¿El "algoritmo constructivo de 10 pasos" está documentado? (precisaría la firma).
- ¿Qué significan los `okr_level` negativos?
- ¿Se acepta la hipótesis de equivalencia por escala decimal como "mismo género"?
