"""Colour runs as candidate units of information.

A *colour run* is a maximal block of physically adjacent top-level cords that
share the same primary colour.  The Huánuco ficha is built out of such blocks
(two white cords, two blue cords, two white cords ...), so the natural question
is whether a colour run tends to be numerically homogeneous.

Two different nulls are needed, and they answer different questions:

``value null``
    Shuffle values among the measured cords of each record.  Keeps colour and
    position, destroys the association between a cord and its value.

``colour null``
    Shuffle colour labels among the cords of each record.  Keeps values and
    position.  If the observed statistic survives *this* null, then colour
    specifically marks the numeric unit rather than mere adjacency doing the
    work.

The whole thing is vectorised with ``reduceat`` so 10 000 replicates are cheap.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np

from .model import Record


@dataclass
class RunTable:
    record: np.ndarray
    value: np.ndarray  # -1 where unmeasured
    color: np.ndarray  # -1 where unknown
    observed: np.ndarray
    color_vocab: list[str]

    @property
    def n_cords(self) -> int:
        return len(self.record)

    # -- run construction --------------------------------------------------
    def run_starts(self, color: np.ndarray) -> np.ndarray:
        n = len(self.record)
        if n == 0:
            return np.array([], dtype=np.int64)
        new_run = np.ones(n, dtype=bool)
        new_run[1:] = (
            (self.record[1:] != self.record[:-1])
            | (color[1:] != color[:-1])
            | (~self.observed[1:])
            | (~self.observed[:-1])
        )
        return np.flatnonzero(new_run)

    def statistics(
        self,
        *,
        color: np.ndarray | None = None,
        value: np.ndarray | None = None,
    ) -> tuple[float, float, int]:
        """(weighted homogeneous share, unweighted share, eligible runs).

        ``color`` and ``value`` are keyword-only on purpose: the two nulls
        substitute exactly one of them, and a positional call once swapped them.
        """
        color = self.color if color is None else color
        value = self.value if value is None else value
        starts = self.run_starts(color)
        if len(starts) == 0:
            return float("nan"), float("nan"), 0
        minima = np.minimum.reduceat(value, starts)
        maxima = np.maximum.reduceat(value, starts)
        equal = minima == maxima
        lengths = np.add.reduceat(np.ones(len(value)), starts)
        observed_count = np.add.reduceat(self.observed.astype(np.int64), starts)
        eligible = (lengths >= 2) & (observed_count == lengths)
        if not eligible.any():
            return float("nan"), float("nan"), 0
        weights = lengths[eligible]
        equal_eligible = equal[eligible]
        return (
            float((equal_eligible * weights).sum() / weights.sum()),
            float(equal_eligible.mean()),
            int(eligible.sum()),
        )

    # -- nulls -------------------------------------------------------------
    def permute_values(self, rng: np.random.Generator) -> np.ndarray:
        """Shuffle measured values inside each record."""
        value = self.value.copy()
        observed_idx = np.flatnonzero(self.observed)
        records = self.record[observed_idx]
        keys = rng.random(len(observed_idx))
        order = np.lexsort((keys, records))
        value[observed_idx] = self.value[observed_idx[order]]
        return value

    def permute_colors(self, rng: np.random.Generator) -> np.ndarray:
        """Shuffle colour labels inside each record."""
        color = self.color.copy()
        known_idx = np.flatnonzero(self.color >= 0)
        records = self.record[known_idx]
        keys = rng.random(len(known_idx))
        order = np.lexsort((keys, records))
        color[known_idx] = self.color[known_idx[order]]
        return color


def build_run_table(records: Iterable[Record], *, level: int = 1) -> RunTable:
    records = list(records)
    vocab: dict[str, int] = {}
    rec_codes: list[int] = []
    values: list[int] = []
    colors: list[int] = []
    observed: list[bool] = []

    for record_code, record in enumerate(records):
        for cord in record.level(level):
            rec_codes.append(record_code)
            if cord.observed:
                values.append(int(cord.value))
                observed.append(True)
            else:
                values.append(-1)
                observed.append(False)
            color = cord.primary_color
            if cord.color_is_known and color is not None:
                colors.append(vocab.setdefault(color, len(vocab)))
            else:
                colors.append(-1)

    return RunTable(
        record=np.array(rec_codes, dtype=np.int64),
        value=np.array(values, dtype=np.int64),
        color=np.array(colors, dtype=np.int64),
        observed=np.array(observed, dtype=bool),
        color_vocab=list(vocab),
    )


@dataclass
class RunTestResult:
    observed_weighted: float
    observed_unweighted: float
    eligible_runs: int
    n_cords: int
    value_null_mean: float
    value_null_sd: float
    value_null_p: float
    value_z: float
    color_null_mean: float
    color_null_sd: float
    color_null_p: float
    color_z: float
    n_permutations: int


def run_homogeneity_test(
    table: RunTable,
    *,
    n_permutations: int = 10_000,
    seed: int = 20261128,
) -> RunTestResult:
    rng = np.random.default_rng(seed)
    observed, observed_unweighted, eligible = table.statistics()

    value_null = np.empty(n_permutations)
    color_null = np.empty(n_permutations)
    for i in range(n_permutations):
        value_null[i] = table.statistics(value=table.permute_values(rng))[0]
        color_null[i] = table.statistics(color=table.permute_colors(rng))[0]

    return RunTestResult(
        observed_weighted=observed,
        observed_unweighted=observed_unweighted,
        eligible_runs=eligible,
        n_cords=table.n_cords,
        value_null_mean=float(value_null.mean()),
        value_null_sd=float(value_null.std()),
        value_null_p=float((np.sum(value_null >= observed) + 1) / (n_permutations + 1)),
        value_z=float((observed - value_null.mean()) / max(value_null.std(), 1e-12)),
        color_null_mean=float(color_null.mean()),
        color_null_sd=float(color_null.std()),
        color_null_p=float((np.sum(color_null >= observed) + 1) / (n_permutations + 1)),
        color_z=float((observed - color_null.mean()) / max(color_null.std(), 1e-12)),
        n_permutations=n_permutations,
    )
