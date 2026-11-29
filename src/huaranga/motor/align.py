"""Alineamiento local entre el modelo (quipu consulta) y un registro del corpus.

Idea: Smith-Waterman sobre la secuencia de colgantes, con una puntuación que mezcla
- *valor* comparado a varias escalas decimales (huaranga 1:1, pachaca 1/10, chunka 1/100,
  y ×10), porque el género es un reparto de una unidad decimal, no una lista fija de números;
- *relaciones* invariantes de escala: pares iguales adyacentes, continuidad de color y
  límites de grupo.

La implementación está vectorizada sobre P secuencias a la vez (p. ej. permutaciones del
modelo nulo), lo que permite calcular valores p para todo el corpus en segundos.

Movimientos permitidos (da = cuerdas del modelo, db = cuerdas del corpus):
  (1,1) emparejar; (1,2)/(1,3) saltar 1-2 cuerdas del corpus; (2,1)/(3,1) saltar 1-2 del modelo.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

import numpy as np

from .load import Cord, Record
from .protocol import Model

SCALES: tuple[float, ...] = (1.0, 10.0, 100.0, 0.1)
SCALE_LABELS = {
    1.0: "1:1 (huarangas)",
    10.0: "1/10 (pachacas)",
    100.0: "1/100 (chunkas)",
    0.1: "×10 (hunu)",
}
MOVES: tuple[tuple[int, int, int], ...] = ((1, 1, 0), (1, 2, 1), (1, 3, 2), (2, 1, 1), (3, 1, 2))


@dataclass(frozen=True)
class Weights:
    exact: float = 3.0  # valor escalado idéntico al del modelo
    approx: float = 1.0  # dentro de la tolerancia relativa
    mismatch: float = -1.0  # valor registrado distinto
    tol: float = 0.25  # tolerancia relativa para "aproximado"
    pair: float = 2.0  # el modelo y el corpus repiten valor respecto de la cuerda anterior
    pair_miss: float = -0.5  # el modelo repite y el corpus no
    color: float = 0.5  # coincide la relación de color con la cuerda anterior
    boundary: float = 1.0  # ambos abren grupo
    boundary_miss: float = -0.5  # solo uno abre grupo
    skip: float = 2.0  # costo por cuerda saltada

    def as_dict(self) -> dict:
        return asdict(self)


# ---------------------------------------------------------------- secuencias


@dataclass
class Seq:
    values: np.ndarray  # (n,) float, NaN = sin dato
    color_same: np.ndarray  # (n,) 1 = igual a la anterior, 0 = distinto, -1 = desconocido
    boundary: np.ndarray  # (n,) bool, abre grupo
    cords: list = field(default_factory=list)


def _color_same(colors: list[str | None]) -> np.ndarray:
    out = np.full(len(colors), -1, dtype=np.int8)
    for j in range(1, len(colors)):
        a, b = colors[j - 1], colors[j]
        if a and b:
            out[j] = 1 if a == b else 0
    return out


def record_seq(rec: Record) -> Seq:
    cords = rec.pendants
    vals = np.array([np.nan if c.value is None else float(c.value) for c in cords], dtype=float)
    bnd = np.zeros(len(cords), dtype=bool)
    for j, c in enumerate(cords):
        if j == 0:
            bnd[j] = True
        else:
            g0, g1 = cords[j - 1].group_id, c.group_id
            bnd[j] = g0 is not None and g1 is not None and g0 != g1
    return Seq(vals, _color_same([c.color for c in cords]), bnd, list(cords))


def model_seq(model: Model) -> Seq:
    return Seq(model.values, _color_same(model.colors), model.boundaries, list(model.cords))


# ---------------------------------------------------------------- puntuación


def _eq_prev(V: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(P,n) -> (iguales a la anterior, conocido)."""
    eq = np.zeros_like(V, dtype=bool)
    known = np.zeros_like(V, dtype=bool)
    eq[:, 1:] = V[:, 1:] == V[:, :-1]
    known[:, 1:] = ~np.isnan(V[:, 1:]) & ~np.isnan(V[:, :-1])
    return eq & known, known


def score_tensor(model: Seq, V: np.ndarray, corpus: Seq, scale: float, w: Weights) -> np.ndarray:
    """Puntuación S[p, i, j] de emparejar la cuerda i del modelo con la j del corpus.

    model.values puede ser (M,) o (Pm, M) (modelos señuelo); V es (Pc, n); Pm o Pc vale 1.
    """
    mv = model.values if model.values.ndim == 2 else model.values[None, :]
    m = mv[:, :, None]  # (Pm,M,1)
    r = V[:, None, :] * scale  # (P,1,n)
    avail = ~np.isnan(r)
    with np.errstate(invalid="ignore", divide="ignore"):
        exact = avail & (np.abs(r - m) < 1e-9)
        approx = avail & ~exact & (np.abs(r - m) <= w.tol * m)
    S = np.where(exact, w.exact, np.where(approx, w.approx, np.where(avail, w.mismatch, 0.0)))

    meq = np.zeros(mv.shape, dtype=bool)
    meq[:, 1:] = mv[:, 1:] == mv[:, :-1]
    ceq, cknown = _eq_prev(V)
    meq3 = meq[:, :, None]
    S += np.where(meq3 & ceq[:, None, :], w.pair, 0.0)
    S += np.where(meq3 & cknown[:, None, :] & ~ceq[:, None, :], w.pair_miss, 0.0)

    mc = model.color_same[:, None]
    cc = corpus.color_same[None, :]
    known = (mc >= 0) & (cc >= 0)
    S += np.where(known & (mc == cc), w.color, np.where(known, -w.color, 0.0))[None]

    mb = model.boundary[:, None]
    cb = corpus.boundary[None, :]
    S += np.where(mb & cb, w.boundary, np.where(mb ^ cb, w.boundary_miss, 0.0))[None]
    return S.astype(np.float32)


def smith_waterman(S: np.ndarray, w: Weights, traceback: bool = False):
    """DP local vectorizado. S: (P,M,n). Devuelve (mejor puntaje (P,), H, T)."""
    P, M, n = S.shape
    H = np.zeros((P, M + 1, n + 1), dtype=np.float32)
    # (la DP usa H[:, i-da, ...] por fila; S ya trae la dimensión P resuelta por broadcasting)
    T = np.zeros((M + 1, n + 1), dtype=np.int8) if traceback else None
    neg = np.float32(-1e9)
    for i in range(1, M + 1):
        best = np.full((P, n), neg, dtype=np.float32)
        arg = np.zeros((P, n), dtype=np.int8)
        for k, (da, db, sk) in enumerate(MOVES):
            if i - da < 0 or db > n:
                continue
            prev = np.full((P, n), neg, dtype=np.float32)
            prev[:, db - 1:] = H[:, i - da, : n + 1 - db] - sk * w.skip
            better = prev > best
            best = np.where(better, prev, best)
            arg = np.where(better, k, arg)
        H[:, i, 1:] = np.maximum(S[:, i - 1, :] + np.maximum(best, 0), 0)
        if traceback:
            T[i, 1:] = np.where(best[0] > 0, arg[0], -1)  # -1 = la alineación empieza aquí
    return H.reshape(P, -1).max(axis=1), H, T


def best_scores(model: Model | Seq, corpus: Seq, V: np.ndarray, w: Weights,
                scales=SCALES) -> tuple[np.ndarray, np.ndarray]:
    """Mejor puntaje sobre todas las escalas para cada fila de V (P,n)."""
    ms = model if isinstance(model, Seq) else model_seq(model)
    P = max(V.shape[0], ms.values.shape[0] if ms.values.ndim == 2 else 1)
    out = np.full(P, 0.0)
    arg = np.zeros(P, dtype=int)
    for s_idx, s in enumerate(scales):
        sc, _, _ = smith_waterman(score_tensor(ms, V, corpus, s, w), w)
        better = sc > out
        out = np.where(better, sc, out)
        arg = np.where(better, s_idx, arg)
    return out, arg


# ---------------------------------------------------------------- explicación


@dataclass
class Match:
    i: int  # índice en el modelo
    j: int  # índice en los colgantes del registro
    service: str
    category: str
    block: str
    model_value: int
    corpus_order: int | None
    corpus_value: int | None
    scaled_value: float | None
    corpus_color: str | None
    kind: str  # exact | approx | mismatch | missing
    pair: bool  # reproduce un par igual del modelo


@dataclass
class Alignment:
    key: str
    score: float
    self_score: float
    scale: float
    matches: list[Match]
    n_pendants: int

    @property
    def norm(self) -> float:
        return self.score / self.self_score if self.self_score else 0.0

    @property
    def scale_label(self) -> str:
        return SCALE_LABELS.get(self.scale, f"1/{self.scale:g}")

    def count(self, kind: str) -> int:
        return sum(m.kind == kind for m in self.matches)

    @property
    def pairs(self) -> int:
        return sum(m.pair for m in self.matches)

    def coverage(self, model: Model) -> float:
        good = sum(m.kind in ("exact", "approx") for m in self.matches)
        return good / len(model.cords)

    def blocks_touched(self) -> list[str]:
        return sorted({m.block for m in self.matches if m.kind in ("exact", "approx")})

    def corpus_span(self) -> tuple[int, int] | None:
        if not self.matches:
            return None
        return self.matches[0].j, self.matches[-1].j


def self_score(model: Model, w: Weights) -> float:
    ms = model_seq(model)
    sc, _ = best_scores(ms, ms, ms.values[None, :], w, scales=(1.0,))
    return float(sc[0])


def align(model: Model, rec: Record, w: Weights = Weights(), scales=SCALES) -> Alignment:
    """Alineamiento observado con traza cuerda a cuerda."""
    ms = model_seq(model)
    cs = record_seq(rec)
    ss = self_score(model, w)
    if len(cs.values) == 0:
        return Alignment(rec.key, 0.0, ss, 1.0, [], 0)
    V = cs.values[None, :]
    best = (-1.0, 1.0, None, None)
    for s in scales:
        sc, H, T = smith_waterman(score_tensor(ms, V, cs, s, w), w, traceback=True)
        if sc[0] > best[0]:
            best = (float(sc[0]), s, H[0], T)
    score, scale, H, T = best
    matches: list[Match] = []
    if score > 0:
        i, j = (int(x) for x in np.unravel_index(int(np.argmax(H)), H.shape))
        meq = np.r_[False, ms.values[1:] == ms.values[:-1]]
        while i > 0 and j > 0 and H[i, j] > 0:
            mc = model.cords[i - 1]
            cc: Cord = cs.cords[j - 1]
            v = cc.value
            if v is None:
                kind, scaled = "missing", None
            else:
                scaled = v * scale
                if abs(scaled - mc.value) < 1e-9:
                    kind = "exact"
                elif abs(scaled - mc.value) <= w.tol * mc.value:
                    kind = "approx"
                else:
                    kind = "mismatch"
            prev_val = cs.cords[j - 2].value if j >= 2 else None
            pair = bool(meq[i - 1] and v is not None and prev_val == v)
            matches.append(Match(i - 1, j - 1, mc.service, mc.category, mc.block, mc.value,
                                 cc.order, v, scaled, cc.color, kind, pair))
            if T[i, j] < 0:
                break
            da, db, _ = MOVES[T[i, j]]
            pi, pj = i - da, j - db
            if pi <= 0 or pj <= 0 or H[pi, pj] <= 0:
                break
            i, j = pi, pj
        matches.reverse()
    return Alignment(rec.key, score, ss, scale, matches, len(cs.values))
