"""Build the adjacent-pair table that all chromatic-numeric tests run on.

A pair is the smallest physical unit of the record: two cords that hang next to
each other from the same parent (or from the primary cord).  We keep the raw
identity of both cords so that any statistical claim can be traced back to
specific catalogue entries.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Iterable, Sequence

from .model import Cord, Record
from .sequences import adjacent_bigrams

_TRAILING_LETTERS = re.compile(r"[A-Z]+$")


@dataclass(frozen=True, slots=True)
class PairRow:
    quipu_id: str
    record_index: int
    left_id: str
    right_id: str
    left_value: int
    right_value: int
    left_color: str
    right_color: str
    left_full_color: str
    right_full_color: str
    same_group: bool
    same_parent: bool
    left_position: int
    right_position: int
    gap_cm: float | None
    values_equal: bool

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def collection_family(alias: str | None) -> str:
    """Group quipus that belong to the same museum accession series.

    ``UR1033C;AS033C`` and ``UR1033D;AS033D`` are two pieces of the same
    collection; treating them as independent observations would understate the
    uncertainty of every corpus-level estimate.
    """
    if not alias:
        return "UNKNOWN"
    tokens = [token.strip() for token in alias.split(";") if token.strip()]
    if not tokens:
        return "UNKNOWN"
    first = _TRAILING_LETTERS.sub("", tokens[0])
    return first or tokens[0]


def build_pair_table(
    records: Iterable[Record], *, level: int = 1
) -> list[PairRow]:
    rows: list[PairRow] = []
    for record in records:
        sequence: Sequence[Cord] = record.level(level)
        if len(sequence) < 2:
            continue
        for bigram in adjacent_bigrams(sequence):
            if not bigram.evaluable:
                continue
            left, right = bigram.left, bigram.right
            rows.append(
                PairRow(
                    quipu_id=record.quipu_id,
                    record_index=record.record_index,
                    left_id=left.cord_id,
                    right_id=right.cord_id,
                    left_value=int(left.value),
                    right_value=int(right.value),
                    left_color=left.primary_color or "UNKNOWN",
                    right_color=right.primary_color or "UNKNOWN",
                    left_full_color=left.color_pattern or "UNKNOWN",
                    right_full_color=right.color_pattern or "UNKNOWN",
                    same_group=left.group_id is not None
                    and left.group_id == right.group_id,
                    same_parent=left.parent_cord_id == right.parent_cord_id,
                    left_position=left.recorded_order,
                    right_position=right.recorded_order,
                    gap_cm=left.group_spacing_cm,
                    values_equal=bool(bigram.values_equal),
                )
            )
    return rows


def restrict_to_frequent(rows: Sequence[PairRow], minimum: int = 100) -> list[PairRow]:
    """Drop colours that are too rare to estimate anything about."""
    counts: dict[str, int] = {}
    for row in rows:
        counts[row.left_color] = counts.get(row.left_color, 0) + 1
        counts[row.right_color] = counts.get(row.right_color, 0) + 1
    frequent = {color for color, count in counts.items() if count >= minimum}
    return [
        row
        for row in rows
        if row.left_color in frequent and row.right_color in frequent
    ]
