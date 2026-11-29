"""Structural signature of a catalogue record, and its distance to the model.

The Huánuco ficha is not a list of numbers to be matched.  What can plausibly
generalise is its *organisation*:

* cords are gathered into groups;
* groups produce subtotals;
* subtotals are decimal-round;
* some groups repeat the same magnitude;
* colour and grouping tend to agree;
* there is a closing / total cord.

Each dimension is scored in [0, 1] and reported separately.  A single composite
is also produced, but only after every component is visible, and the composite
is calibrated against a within-record permutation null so that a high score can
be read as "unusual for this record's own values" rather than "looks like the
model".
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from math import comb
from typing import Iterable

import numpy as np

from .model import Cord, Record

DEFAULT_WEIGHTS = {
    "hierarchy": 0.20,
    "sum_links": 0.25,
    "roundness": 0.15,
    "repeats": 0.15,
    "colour_alignment": 0.15,
    "quality": 0.10,
}


@dataclass
class GroupSummary:
    group_id: int
    cord_ids: tuple[str, ...]
    values: tuple[int, ...]
    complete: bool

    @property
    def total(self) -> int | None:
        return sum(self.values) if self.complete else None

    @property
    def n_cords(self) -> int:
        return len(self.cord_ids)


def group_table(record: Record, *, level: int = 1) -> list[GroupSummary]:
    """Group the top-level cords by ``okr_group_id``, preserving order."""
    buckets: dict[int, list[Cord]] = defaultdict(list)
    order: list[int] = []
    for cord in record.level(level):
        key = cord.group_id if cord.group_id is not None else -1
        if key not in buckets:
            order.append(key)
        buckets[key].append(cord)
    out: list[GroupSummary] = []
    for key in order:
        cords = buckets[key]
        complete = all(cord.observed for cord in cords)
        out.append(
            GroupSummary(
                group_id=key,
                cord_ids=tuple(cord.cord_id for cord in cords),
                values=tuple(int(cord.value) for cord in cords if cord.observed),
                complete=complete,
            )
        )
    return out


def adjusted_rand_index(a: list[int], b: list[int]) -> float:
    """Agreement between two partitions of the same elements, chance-corrected."""
    if len(a) != len(b) or len(a) < 2:
        return 0.0
    n = len(a)
    contingency: Counter[tuple[int, int]] = Counter(zip(a, b))
    rows: Counter[int] = Counter(a)
    cols: Counter[int] = Counter(b)

    def _pairs(count: int) -> int:
        return comb(count, 2) if count >= 2 else 0

    index = sum(_pairs(count) for count in contingency.values())
    row_sum = sum(_pairs(count) for count in rows.values())
    col_sum = sum(_pairs(count) for count in cols.values())
    expected = row_sum * col_sum / _pairs(n) if _pairs(n) else 0.0
    maximum = 0.5 * (row_sum + col_sum)
    if maximum == expected:
        return 0.0
    return (index - expected) / (maximum - expected)


def colour_runs_labels(record: Record, *, level: int = 1) -> list[int]:
    labels: list[int] = []
    current = None
    code = -1
    for cord in record.level(level):
        color = cord.primary_color if cord.color_is_known else None
        if color != current:
            current = color
            code += 1
        labels.append(code)
    return labels


def group_labels(record: Record, *, level: int = 1) -> list[int]:
    labels: list[int] = []
    mapping: dict[int, int] = {}
    for cord in record.level(level):
        key = cord.group_id if cord.group_id is not None else -1
        labels.append(mapping.setdefault(key, len(mapping)))
    return labels


@dataclass
class Signature:
    quipu_id: str
    record_index: int
    n_top: int
    n_groups: int
    n_levels: int
    completeness: float
    dimensions: dict[str, float]
    details: dict[str, object] = field(default_factory=dict)
    composite: float = 0.0

    def as_dict(self) -> dict[str, object]:
        return {
            "quipu_id": self.quipu_id,
            "record_index": self.record_index,
            "n_top": self.n_top,
            "n_groups": self.n_groups,
            "n_levels": self.n_levels,
            "completeness": round(self.completeness, 4),
            **{key: round(value, 4) for key, value in self.dimensions.items()},
            "composite": round(self.composite, 4),
        }


def compute_signature(
    record: Record,
    *,
    weights: dict[str, float] | None = None,
    level: int = 1,
) -> Signature:
    weights = weights or DEFAULT_WEIGHTS
    sequence = record.level(level)
    groups = group_table(record, level=level)
    complete_groups = [g for g in groups if g.complete and g.n_cords >= 1]
    values = Counter(cord.value for cord in sequence if cord.observed)

    # -- hierarchy ---------------------------------------------------------
    levels = len({cord.level for cord in record.cords if cord.level > 0})
    hierarchy = min(1.0, (levels - 1) / 3.0) * min(1.0, len(groups) / 4.0)

    # -- group sums that reappear as another cord's value ------------------
    links = 0
    for group in complete_groups:
        total = group.total
        if total is None:
            continue
        available = values.get(total, 0)
        own = sum(1 for value in group.values if value == total)
        if available - own > 0:
            links += 1
    sum_links = min(1.0, links / max(1, len(groups)))

    # -- decimal roundness of group sums -----------------------------------
    totals = [g.total for g in complete_groups if g.total is not None]
    roundness = (
        sum(1 for total in totals if total % 10 == 0) / len(totals) if totals else 0.0
    )

    # -- repeated group magnitudes -----------------------------------------
    pairs_equal = 0
    pairs_total = 0
    for i in range(len(totals)):
        for j in range(i + 1, len(totals)):
            pairs_total += 1
            if totals[i] == totals[j]:
                pairs_equal += 1
    repeats = pairs_equal / pairs_total if pairs_total else 0.0

    # -- colour / group agreement ------------------------------------------
    if len(sequence) >= 3:
        colour_alignment = max(
            0.0, adjusted_rand_index(colour_runs_labels(record, level=level), group_labels(record, level=level))
        )
    else:
        colour_alignment = 0.0

    # -- data quality ------------------------------------------------------
    completeness = record.top_level_completeness

    dimensions = {
        "hierarchy": float(hierarchy),
        "sum_links": float(sum_links),
        "roundness": float(roundness),
        "repeats": float(repeats),
        "colour_alignment": float(colour_alignment),
        "quality": float(completeness),
    }
    composite = sum(weights[name] * dimensions[name] for name in weights)

    return Signature(
        quipu_id=record.quipu_id,
        record_index=record.record_index,
        n_top=len(sequence),
        n_groups=len(groups),
        n_levels=levels,
        completeness=completeness,
        dimensions=dimensions,
        details={
            "group_totals": totals,
            "sum_links": links,
            "equal_group_pairs": pairs_equal,
            "group_pairs": pairs_total,
        },
        composite=float(composite),
    )


# ---------------------------------------------------------------------------
# Null calibration
# ---------------------------------------------------------------------------


def _permuted_values(record: Record, rng: np.random.Generator, *, level: int = 1) -> dict[str, int]:
    sequence = record.level(level)
    measured = [cord for cord in sequence if cord.observed]
    shuffled = rng.permutation([int(cord.value) for cord in measured])
    return {cord.cord_id: int(value) for cord, value in zip(measured, shuffled)}


def _signature_from_values(
    record: Record,
    values: dict[str, int],
    *,
    weights: dict[str, float],
    level: int = 1,
) -> float:
    """Composite score recomputed with substituted values."""
    sequence = record.level(level)
    groups = group_table(record, level=level)

    def value_of(cord: Cord) -> int | None:
        if not cord.observed:
            return None
        return values.get(cord.cord_id, int(cord.value))

    group_totals: list[int] = []
    for group in groups:
        cords = [record.cord(cord_id) for cord_id in group.cord_ids]
        vals = [value_of(cord) for cord in cords]
        if any(v is None for v in vals):
            continue
        group_totals.append(int(sum(vals)))

    all_values = Counter(
        value_of(cord) for cord in sequence if value_of(cord) is not None
    )

    links = 0
    for group in groups:
        cords = [record.cord(cord_id) for cord_id in group.cord_ids]
        vals = [value_of(cord) for cord in cords]
        if any(v is None for v in vals):
            continue
        total = int(sum(vals))
        own = sum(1 for value in vals if value == total)
        if all_values.get(total, 0) - own > 0:
            links += 1
    sum_links = min(1.0, links / max(1, len(groups)))

    roundness = (
        sum(1 for total in group_totals if total % 10 == 0) / len(group_totals)
        if group_totals
        else 0.0
    )
    pairs_equal = 0
    pairs_total = 0
    for i in range(len(group_totals)):
        for j in range(i + 1, len(group_totals)):
            pairs_total += 1
            if group_totals[i] == group_totals[j]:
                pairs_equal += 1
    repeats = pairs_equal / pairs_total if pairs_total else 0.0

    base = compute_signature(record, weights=weights, level=level)
    dimensions = dict(base.dimensions)
    dimensions["sum_links"] = float(sum_links)
    dimensions["roundness"] = float(roundness)
    dimensions["repeats"] = float(repeats)
    return float(sum(weights[name] * dimensions[name] for name in weights))


@dataclass
class NullCalibration:
    observed: float
    null_mean: float
    null_sd: float
    z: float
    p_value: float
    n_permutations: int


def calibrate(
    record: Record,
    signature: Signature,
    *,
    n_permutations: int = 200,
    seed: int = 20261128,
    weights: dict[str, float] | None = None,
    level: int = 1,
) -> NullCalibration:
    weights = weights or DEFAULT_WEIGHTS
    rng = np.random.default_rng(seed)
    null = np.empty(n_permutations)
    for i in range(n_permutations):
        null[i] = _signature_from_values(
            record,
            _permuted_values(record, rng, level=level),
            weights=weights,
            level=level,
        )
    sd = float(null.std())
    return NullCalibration(
        observed=signature.composite,
        null_mean=float(null.mean()),
        null_sd=sd,
        z=float((signature.composite - null.mean()) / max(sd, 1e-12)),
        p_value=float((np.sum(null >= signature.composite) + 1) / (n_permutations + 1)),
        n_permutations=n_permutations,
    )
