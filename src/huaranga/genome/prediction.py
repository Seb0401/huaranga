"""Predictive validation: can the colour rule reconstruct a hidden value?

A pattern that is statistically enriched is not necessarily useful.  The test
here is deliberately brutal: hide one measured cord, predict its value from the
rest of its own record, and compare predictors on exactly the same cords.

* ``record_mode``    - most frequent value in the record (frequency baseline)
* ``neighbour``      - copy the value of the adjacent cord, whatever its colour
* ``colour``         - copy the value of an adjacent cord *of the same colour*
* ``colour_group``   - as ``colour``, else the mode of the same group

``neighbour`` is the key control: it isolates "colour marks the unit" from
"adjacent cords happen to be similar".  ``record_mode`` is the key reference:
if a four-parameter colour rule cannot beat the most frequent value, it is not
yet a decoder.

Results are reported separately for the cords where a same-colour neighbour
exists and for the rest, because a rule can only be judged where it applies.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable

from .model import Cord, Record

SUBSETS = ("all", "colour_neighbour", "no_colour_neighbour")


@dataclass
class PredictionReport:
    n_targets: int
    n_with_colour_neighbour: int
    counts: dict[str, dict[str, list[int]]] = field(default_factory=dict)

    def accuracy(self, rule: str, subset: str = "all") -> float:
        correct, n = self.counts.get(rule, {}).get(subset, [0, 0])
        return correct / n if n else float("nan")

    def n(self, subset: str = "all") -> int:
        for rule in self.counts.values():
            if subset in rule:
                return rule[subset][1]
        return 0

    def table(self, subset: str = "all") -> list[tuple[str, int, float]]:
        rows = []
        for rule, subsets in self.counts.items():
            correct, n = subsets.get(subset, [0, 0])
            if n:
                rows.append((rule, n, correct / n))
        return sorted(rows, key=lambda row: row[2], reverse=True)


def _mode(values: Iterable[int], fallback: int = 1) -> int:
    counts = Counter(values)
    if not counts:
        return fallback
    return counts.most_common(1)[0][0]


def predict_record(
    record: Record,
    *,
    level: int = 1,
    global_mode: int = 1,
) -> dict[str, dict[str, list[int]]]:
    """Return ``rule -> subset -> [correct, n]`` for one record."""
    sequence = list(record.level(level))
    rules = ("global_mode", "record_mode", "neighbour", "colour", "colour_group")
    results = {rule: {subset: [0, 0] for subset in SUBSETS} for rule in rules}

    measured = [cord.value for cord in sequence if cord.observed]
    record_mode = _mode(measured, global_mode)
    by_group: dict[int, list[int]] = {}
    for cord in sequence:
        if cord.observed and cord.group_id is not None:
            by_group.setdefault(cord.group_id, []).append(int(cord.value))

    for index, cord in enumerate(sequence):
        if not cord.observed:
            continue
        neighbours: list[Cord] = []
        if index > 0:
            neighbours.append(sequence[index - 1])
        if index + 1 < len(sequence):
            neighbours.append(sequence[index + 1])
        measured_neighbours = [n for n in neighbours if n.observed]
        if not measured_neighbours:
            continue

        truth = int(cord.value)
        same_colour = [
            n
            for n in measured_neighbours
            if cord.color_is_known
            and n.color_is_known
            and n.primary_color == cord.primary_color
        ]
        subset = "colour_neighbour" if same_colour else "no_colour_neighbour"

        # group mode must not see the hidden cord, so drop one occurrence
        group_values = list(by_group.get(cord.group_id, []))
        if truth in group_values:
            group_values.remove(truth)

        predictions = {
            "global_mode": global_mode,
            "record_mode": record_mode,
            "neighbour": int(measured_neighbours[0].value),
            "colour": int(same_colour[0].value) if same_colour else record_mode,
            "colour_group": (
                int(same_colour[0].value)
                if same_colour
                else (_mode(group_values, record_mode) if group_values else record_mode)
            ),
        }
        for rule, prediction in predictions.items():
            for key in ("all", subset):
                results[rule][key][1] += 1
                if prediction == truth:
                    results[rule][key][0] += 1

    return results


def prediction_report(records: Iterable[Record], *, level: int = 1) -> PredictionReport:
    records = list(records)
    all_values = [
        cord.value for record in records for cord in record.level(level) if cord.observed
    ]
    global_mode = _mode(all_values, 1)

    counts: dict[str, dict[str, list[int]]] = {}
    for record in records:
        for rule, subsets in predict_record(
            record, level=level, global_mode=global_mode
        ).items():
            bucket = counts.setdefault(
                rule, {subset: [0, 0] for subset in SUBSETS}
            )
            for subset, (correct, n) in subsets.items():
                bucket[subset][0] += correct
                bucket[subset][1] += n

    n_targets = counts.get("colour", {}).get("all", [0, 0])[1]
    n_with = counts.get("colour", {}).get("colour_neighbour", [0, 0])[1]
    return PredictionReport(
        n_targets=n_targets, n_with_colour_neighbour=n_with, counts=counts
    )
