"""Domain model for the quipu structural genome.

Design rules
------------
1. A missing value is never a zero.  ``value_status`` is preserved verbatim and
   ``Cord.observed`` is the only gate that lets a value enter an arithmetic
   operation.
2. Every cord keeps its original ``cord_id`` so that any detection can be traced
   back to the catalogue record.
3. A record is the unit of analysis, not a quipu.  Five quipus in the Medium
   edition carry more than one catalogue record (KH ficha); merging them would
   create phantom adjacencies.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable, Iterator

# ``recorded_order`` is not unique inside a record (1011 duplicated groups in the
# Medium edition, mostly at level 2).  We therefore keep the catalogue order and
# break ties with the numeric suffix of ``cord_id``, which is monotonic in the
# source archive (as1_as9:cord:3059003, okr:cord:3000762, huanuco:cord:3).
_NUMERIC_SUFFIX = re.compile(r"(\d+)$")


def cord_sort_key(cord_id: str, recorded_order: int) -> tuple[int, int, str]:
    """Deterministic total order for cords sharing a recorded position."""
    match = _NUMERIC_SUFFIX.search(cord_id)
    suffix = int(match.group(1)) if match else 0
    return (recorded_order, suffix, cord_id)


@dataclass(frozen=True, slots=True)
class Cord:
    cord_id: str
    quipu_id: str
    record_index: int
    recorded_order: int
    value: int | None
    value_status: str
    color_pattern: str | None
    color_status: str
    level: int
    parent_cord_id: str | None
    classification: str | None
    group_id: int | None
    group_spacing_cm: float | None

    # -- arithmetic gate ---------------------------------------------------
    @property
    def observed(self) -> bool:
        """True only when a real knot value was recorded.

        ``no_knots`` means the cord exists but carries no knots: that is an
        absence of data, not the number zero.  ``invalid_contribution`` and
        ``omitted_knots`` are likewise excluded from arithmetic.
        """
        return self.value_status == "available" and self.value is not None

    # -- colour ------------------------------------------------------------
    @property
    def colors(self) -> tuple[str, ...]:
        """Colour intervals in order, e.g. ``MB:W`` -> ``("MB", "W")``."""
        if not self.color_pattern:
            return ()
        return tuple(part for part in self.color_pattern.split(":") if part)

    @property
    def primary_color(self) -> str | None:
        colors = self.colors
        return colors[0] if colors else None

    @property
    def color_is_known(self) -> bool:
        return self.color_status == "complete" and bool(self.colors)

    # -- hierarchy ---------------------------------------------------------
    @property
    def is_root(self) -> bool:
        return self.parent_cord_id is None

    @property
    def sort_key(self) -> tuple[int, int, str]:
        return cord_sort_key(self.cord_id, self.recorded_order)


@dataclass(slots=True)
class Record:
    """One catalogue record (KH ficha) of one quipu."""

    quipu_id: str
    record_index: int
    cords: tuple[Cord, ...]
    _by_id: dict[str, Cord] = field(default_factory=dict, repr=False)
    _children: dict[str, tuple[Cord, ...]] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        self._by_id = {cord.cord_id: cord for cord in self.cords}
        children: dict[str, list[Cord]] = {}
        for cord in self.cords:
            if cord.parent_cord_id is not None:
                children.setdefault(cord.parent_cord_id, []).append(cord)
        self._children = {
            parent: tuple(sorted(kids, key=lambda c: c.sort_key))
            for parent, kids in children.items()
        }

    # -- access ------------------------------------------------------------
    def cord(self, cord_id: str) -> Cord:
        return self._by_id[cord_id]

    def children_of(self, cord_id: str) -> tuple[Cord, ...]:
        return self._children.get(cord_id, ())

    def level(self, level: int) -> tuple[Cord, ...]:
        return tuple(cord for cord in self.cords if cord.level == level)

    @property
    def top_level(self) -> tuple[Cord, ...]:
        """Pendant cords hanging directly from the primary cord.

        Level 1 is the catalogue convention for "attached to the primary cord".
        A handful of records use negative levels for unresolved subsidiaries;
        those are reachable through ``parent_cord_id`` but are not top level.
        """
        return self.level(1)

    # -- quality -----------------------------------------------------------
    @property
    def top_level_completeness(self) -> float:
        top = self.top_level
        if not top:
            return 0.0
        return sum(1 for cord in top if cord.observed) / len(top)

    @property
    def unknown_value_cords(self) -> tuple[Cord, ...]:
        return tuple(cord for cord in self.cords if not cord.observed)

    def summary(self) -> dict[str, object]:
        return {
            "quipu_id": self.quipu_id,
            "record_index": self.record_index,
            "cords": len(self.cords),
            "top_level": len(self.top_level),
            "top_level_completeness": round(self.top_level_completeness, 4),
            "unknown_values": len(self.unknown_value_cords),
        }


def ordered(cords: Iterable[Cord]) -> tuple[Cord, ...]:
    return tuple(sorted(cords, key=lambda cord: cord.sort_key))


def iter_pairs(cords: Iterable[Cord]) -> Iterator[tuple[Cord, Cord]]:
    """Yield adjacent pairs without skipping over missing data.

    Adjacency is a physical property of the record, so a cord with ``no_knots``
    still separates its neighbours.  Callers must check ``observed`` themselves.
    """
    seq = list(cords)
    for left, right in zip(seq, seq[1:]):
        yield left, right
