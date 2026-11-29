"""Canonical encodings of a catalogue record.

Two independent alphabets are produced for the same physical sequence:

* the **value alphabet** (``AABBCC`` style), which captures equality structure
  and is invariant to scale;
* the **colour alphabet**, which captures the chromatic series.

Keeping them separate is what lets us ask whether colour *predicts* value
instead of assuming it.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby
from typing import Callable, Iterable, Sequence

from .model import Cord, Record


def top_level(record: Record) -> tuple[Cord, ...]:
    return record.top_level


def observed_only(cords: Iterable[Cord]) -> tuple[Cord, ...]:
    return tuple(cord for cord in cords if cord.observed)


def contiguous_observed_runs(
    cords: Sequence[Cord], minimum: int = 2
) -> list[tuple[Cord, ...]]:
    """Maximal runs of consecutive cords that all carry a knot value.

    A cord with ``no_knots`` breaks the run: we cannot claim two cords are
    adjacent in the value sequence when an unmeasured cord sits between them.
    """
    runs: list[tuple[Cord, ...]] = []
    current: list[Cord] = []
    for cord in cords:
        if cord.observed:
            current.append(cord)
        else:
            if len(current) >= minimum:
                runs.append(tuple(current))
            current = []
    if len(current) >= minimum:
        runs.append(tuple(current))
    return runs


def equal_value_runs(cords: Sequence[Cord], minimum: int = 2) -> list[tuple[Cord, ...]]:
    """Maximal runs of consecutive observed cords sharing the same value.

    An unmeasured cord closes the current run: equality across a gap is not
    observable and must not be asserted.
    """
    runs: list[tuple[Cord, ...]] = []
    current: list[Cord] = []
    for cord in cords:
        if not cord.observed:
            if len(current) >= minimum:
                runs.append(tuple(current))
            current = []
            continue
        if current and current[-1].value == cord.value:
            current.append(cord)
        else:
            if len(current) >= minimum:
                runs.append(tuple(current))
            current = [cord]
    if len(current) >= minimum:
        runs.append(tuple(current))
    return runs


@dataclass(frozen=True, slots=True)
class Bigram:
    """A pair of physically adjacent cords and their colour pair."""

    left: Cord
    right: Cord

    @property
    def colors(self) -> tuple[str | None, str | None]:
        return (self.left.primary_color, self.right.primary_color)

    @property
    def full_colors(self) -> tuple[str | None, str | None]:
        return (self.left.color_pattern, self.right.color_pattern)

    @property
    def values_equal(self) -> bool:
        return (
            self.left.observed
            and self.right.observed
            and self.left.value == self.right.value
        )

    @property
    def evaluable(self) -> bool:
        return (
            self.left.observed
            and self.right.observed
            and self.left.primary_color is not None
            and self.right.primary_color is not None
        )


def adjacent_bigrams(cords: Sequence[Cord]) -> list[Bigram]:
    return [Bigram(left, right) for left, right in zip(cords, cords[1:])]


def bigram_key(bigram: Bigram) -> tuple[str | None, str | None]:
    return bigram.colors


def value_signature(cords: Sequence[Cord]) -> str:
    """Abstract equality signature, e.g. ``[400,400,150,150]`` -> ``AABB``.

    Unknown values are rendered as ``?`` and never collapse into an existing
    letter, because two unmeasured cords are not known to be equal.
    """
    labels: dict[int, str] = {}
    out: list[str] = []
    for cord in cords:
        if not cord.observed:
            out.append("?")
            continue
        value = cord.value
        if value not in labels:
            labels[value] = _label(len(labels))
        out.append(labels[value])
    return "".join(out)


def color_signature(cords: Sequence[Cord]) -> str:
    labels: dict[str, str] = {}
    out: list[str] = []
    for cord in cords:
        color = cord.primary_color
        if color is None:
            out.append("?")
            continue
        if color not in labels:
            labels[color] = _label(len(labels))
        out.append(labels[color])
    return "".join(out)


def _label(index: int) -> str:
    if index < 26:
        return chr(ord("A") + index)
    return f"Z{index - 25}"


def segmentation(
    cords: Sequence[Cord], key: Callable[[Cord], object]
) -> list[tuple[Cord, ...]]:
    """Split a sequence wherever ``key`` changes, preserving order."""
    segments: list[tuple[Cord, ...]] = []
    for _, group in groupby(cords, key=key):
        segments.append(tuple(group))
    return segments


def run_length_encoding(symbols: Sequence[str]) -> list[tuple[str, int]]:
    return [(symbol, len(list(group))) for symbol, group in groupby(symbols)]


def normalized_profile(values: Sequence[int]) -> tuple[float, ...]:
    total = sum(values)
    if total <= 0:
        return tuple(0.0 for _ in values)
    return tuple(value / total for value in values)
