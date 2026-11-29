from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from huaranga.genome.loader import load_cords, load_inventory
from huaranga.genome.model import Cord, cord_sort_key
from huaranga.genome.sequences import (
    adjacent_bigrams,
    color_signature,
    contiguous_observed_runs,
    equal_value_runs,
    normalized_profile,
    value_signature,
)

DB = Path(__file__).resolve().parents[1] / "data" / "quipus.sqlite"

pytestmark = pytest.mark.skipif(not DB.exists(), reason="Medium edition not present in data/")


@pytest.fixture(scope="module")
def records():
    return load_cords(DB)


@pytest.fixture(scope="module")
def inventory():
    return load_inventory(DB)


# ---------------------------------------------------------------------------
# Catalogue-level invariants
# ---------------------------------------------------------------------------


def test_corpus_shape(records, inventory):
    assert len(inventory) == 600
    assert sum(len(rec.cords) for rec in records.values()) == 52_706
    assert len(records) == 588


def test_kh0002_has_31_cords(records, inventory):
    """Reference check from the reconstruction guide: KH0002 = 14 / 16 / 1."""
    quipu_id = next(qid for qid, row in inventory.items() if "KH0002" in (row["okr_ids"] or ""))
    record = records[(quipu_id, 1)]
    assert len(record.cords) == 31
    assert len(record.level(1)) == 14
    assert len(record.level(2)) == 16
    assert len(record.level(3)) == 1


def test_missing_values_are_not_zero(records):
    for record in records.values():
        for cord in record.cords:
            if cord.value_status != "available":
                assert cord.value is None
                assert cord.observed is False


def test_every_cord_keeps_its_original_id(records):
    ids = [cord.cord_id for rec in records.values() for cord in rec.cords]
    assert len(ids) == len(set(ids))


def test_record_sorting_is_deterministic(records):
    for record in records.values():
        keys = [cord.sort_key for cord in record.cords]
        assert keys == sorted(keys)


def test_sort_key_breaks_recorded_order_ties():
    left = cord_sort_key("as1_as9:cord:3059003", 1)
    right = cord_sort_key("as1_as9:cord:3059012", 1)
    assert left < right


# ---------------------------------------------------------------------------
# Encoding
# ---------------------------------------------------------------------------


def _cord(value, color="W", status="available", order=1, cord_id="c1"):
    return Cord(
        cord_id=cord_id,
        quipu_id="QU0001",
        record_index=1,
        recorded_order=order,
        value=value,
        value_status=status,
        color_pattern=color,
        color_status="complete",
        level=1,
        parent_cord_id=None,
        classification=None,
        group_id=None,
        group_spacing_cm=None,
    )


def test_value_signature_is_scale_invariant():
    a = [_cord(400, order=i) for i in range(2)] + [_cord(150, order=2 + i) for i in range(2)]
    b = [_cord(50, order=i) for i in range(2)] + [_cord(90, order=2 + i) for i in range(2)]
    assert value_signature(a) == value_signature(b) == "AABB"


def test_unknown_values_never_collapse_into_a_letter():
    cords = [_cord(7, order=1), _cord(None, status="no_knots", order=2)]
    assert value_signature(cords) == "A?"


def test_color_signature_uses_primary_colour():
    cords = [
        _cord(1, color="MB:W", order=1),
        _cord(2, color="W", order=2),
        _cord(3, color="MB", order=3),
    ]
    assert color_signature(cords) == "ABA"


def test_equal_value_runs_break_on_unmeasured_cord():
    cords = [
        _cord(5, order=1),
        _cord(5, order=2),
        _cord(None, status="no_knots", order=3),
        _cord(5, order=4),
        _cord(5, order=5),
    ]
    runs = equal_value_runs(cords)
    assert [len(run) for run in runs] == [2, 2]


def test_contiguous_observed_runs_respects_gaps():
    cords = [
        _cord(5, order=1),
        _cord(5, order=2),
        _cord(None, status="no_knots", order=3),
        _cord(5, order=4),
    ]
    runs = contiguous_observed_runs(cords)
    assert [len(run) for run in runs] == [2]


def test_bigram_requires_both_cords_observed():
    bigram = adjacent_bigrams([_cord(5, order=1), _cord(None, status="no_knots", order=2)])[0]
    assert bigram.evaluable is False
    assert bigram.values_equal is False


def test_normalized_profile():
    assert normalized_profile([1, 1, 2]) == (0.25, 0.25, 0.5)
    assert normalized_profile([0, 0]) == (0.0, 0.0)


# ---------------------------------------------------------------------------
# Raw SQL cross-check: the loader must not reshape the source
# ---------------------------------------------------------------------------


def test_loader_matches_sql_counts(records):
    conn = sqlite3.connect(DB)
    try:
        expected = dict(
            conn.execute(
                "select okr_level, count(*) from cord group by okr_level"
            ).fetchall()
        )
    finally:
        conn.close()
    observed: dict[int, int] = {}
    for record in records.values():
        for cord in record.cords:
            observed[cord.level] = observed.get(cord.level, 0) + 1
    assert observed == expected
