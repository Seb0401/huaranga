"""Modelos nulos: ¿el parecido con Huánuco podría ser casualidad?

N1 (por defecto): permutar los valores registrados dentro del mismo registro.
    Conserva: número de cuerdas, distribución de valores, colores, grupos y posiciones
    sin dato. Rompe: el orden de los valores (pares, bloques, secuencia del protocolo).
    Es exigente: un quipu lleno de 40 y 400 no gana por tener esos valores, sino por
    tenerlos en el orden y con la estructura del modelo.

N2 (señuelo, ver decoy_scores): barajar el orden de las rachas del MODELO y alinear contra
    el registro real. Controla la estructura propia del registro.

El valor p empírico es (1 + #{nulo >= observado}) / (1 + P). Luego se corrige por
comparaciones múltiples con Benjamini-Hochberg sobre todos los registros probados.
"""

from __future__ import annotations

import numpy as np

from .align import SCALES, Seq, Weights, best_scores, model_seq
from .protocol import Model


def permute_values(values: np.ndarray, P: int, rng: np.random.Generator) -> np.ndarray:
    avail = ~np.isnan(values)
    V = np.tile(values, (P, 1))
    if avail.sum() > 1:
        V[:, avail] = rng.permuted(np.tile(values[avail], (P, 1)), axis=1)
    return V


def null_scores(model: Model, cs: Seq, P: int, rng: np.random.Generator,
                w: Weights = Weights(), batch: int = 250, scales=SCALES) -> np.ndarray:
    ms = model_seq(model)
    out = []
    left = P
    while left > 0:
        b = min(batch, left)
        sc, _ = best_scores(ms, cs, permute_values(cs.values, b, rng), w, scales)
        out.append(sc)
        left -= b
    return np.concatenate(out)


def decoy_models(values: np.ndarray, P: int, rng: np.random.Generator) -> np.ndarray:
    """Modelos señuelo: barajar el orden de las *rachas* de valores iguales del modelo.

    Conserva el multiconjunto de valores y la estructura de pares (400·400 se mueve junto);
    rompe el orden específico de los servicios de Huánuco.
    """
    runs: list[list[float]] = []
    for v in values:
        if runs and runs[-1][0] == v:
            runs[-1].append(v)
        else:
            runs.append([v])
    out = np.empty((P, len(values)))
    for p in range(P):
        order = rng.permutation(len(runs))
        out[p] = [v for k in order for v in runs[k]]
    return out


def decoy_scores(model: Model, cs: Seq, P: int, rng: np.random.Generator,
                 w: Weights = Weights(), batch: int = 250, scales=SCALES) -> np.ndarray:
    """N2: ¿el orden de Huánuco encaja mejor que órdenes alternativos del mismo modelo?

    Controla la estructura propia del registro (rachas, repeticiones), que N1 no controla.
    """
    ms = model_seq(model)
    V = cs.values[None, :]
    out, left = [], P
    while left > 0:
        b = min(batch, left)
        dm = Seq(decoy_models(ms.values, b, rng), ms.color_same, ms.boundary, ms.cords)
        sc, _ = best_scores(dm, cs, V, w, scales)
        out.append(sc)
        left -= b
    return np.concatenate(out)


def empirical_p(observed: float, null: np.ndarray) -> float:
    return float((1 + np.sum(null >= observed - 1e-6)) / (1 + len(null)))


def benjamini_hochberg(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, dtype=float)
    q = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    pv = p[ok]
    n = len(pv)
    if n == 0:
        return q
    order = np.argsort(pv)
    ranked = pv[order] * n / np.arange(1, n + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    res = np.empty(n)
    res[order] = np.minimum(ranked, 1.0)
    q[ok] = res
    return q
