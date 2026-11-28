from dataclasses import replace

import numpy as np
import pytest

from huaranga.genome.alignment import align
from huaranga.genome.families import families
from huaranga.genome.loader import load_cords, load_inventory
from huaranga.genome.model_reference import ADMINISTRATIVE_REFERENCE, block_sums, reference_record
from huaranga.genome.render import reconstruction
from huaranga.genome.validation import _constant_statistics, _expected, constant_scan

from test_loader import DB


def test_reference_aligns_at_both_scales_and_preserves_official_blocks():
    reference = reference_record()
    scaled = replace(reference, cords=tuple(replace(c, value=c.value * 3) for c in reference.cords))
    rng = np.random.default_rng(12)
    assert block_sums() == {'state': 2000, 'local': 1880, 'excluded': 148}
    assert ADMINISTRATIVE_REFERENCE == 4000
    for fixture in (reference, scaled):
        match = align(fixture, rng, permutations=19)
        assert match is not None
        assert match.score == pytest.approx(1)
        assert [part[0].recorded_order for part in match.parts] == [1, 3, 7, 13, 25, 26]
        assert all(c.recorded_order not in (22, 23, 24) for part in match.parts for c in part)


def test_missing_block_value_is_neither_zero_nor_usable():
    reference = reference_record()
    cords = tuple(replace(c, value=None, value_status='no_knots') if c.cord_id == 'huanuco:cord:1'
                  else c for c in reference.cords)
    match = align(replace(reference, cords=cords), np.random.default_rng(10), 9)
    assert match is not None and match.score < 1
    assert all(c.observed for part in match.parts for c in part)


def test_reconstruction_maps_original_cords_to_unique_boxes():
    reference = reference_record()
    match = align(reference, np.random.default_rng(12), 9)
    svg, boxes = reconstruction(reference, match, [])
    assert len(boxes) == len(reference.top_level) == 26
    assert len({box[0] for box in boxes.values()}) == len(boxes)
    assert all(f'data-cord-id="{cid}"' in svg for cid in boxes)


def test_fixed_value_requires_both_position_and_equation():
    values = np.array([[[106, 15, 91], [206, 15, 191], [45, 15, 21]],
                       [[15, 106, 91], [206, 191, 15], [45, 15, 21]]])
    assert _constant_statistics(values).tolist() == [2, 1]


def test_conditional_equality_uses_sampling_without_replacement():
    strata = {0: 'W', 1: 'W', 2: 'LC'}
    counts = {'W': {10: 1, 11: 1}, 'LC': {10: 1, 11: 0}}
    assert _expected(0, 1, strata, counts, {'W': 2, 'LC': 1}) == 0
    assert _expected(0, 2, strata, counts, {'W': 2, 'LC': 1}) == .5


@pytest.mark.skipif(not DB.exists(), reason='Corpus Medium ausente')
def test_documented_archives_remain_together_and_cords_keep_positions():
    inventory = load_inventory(DB)
    family = families(inventory)
    known = {f'KH{i:04d}' for i in range(35, 42)}
    pieces = {qid for qid, row in inventory.items()
              if any(kh in str(row['okr_ids']) for kh in known)}
    assert len(pieces) == 7
    assert len({family[qid] for qid in pieces}) == 1
    assert family['QU0488'] == family['QU0489'] == family['QU0499']
    record = load_cords(DB)['QU0488', 1]
    assert [c.value for c in record.top_level[:3]] == [106, 15, 91]


@pytest.mark.skipif(not DB.exists(), reason='Corpus Medium ausente')
def test_recurring_46_keeps_its_counterexamples_and_circular_null():
    record = load_cords(DB)['QU0491', 1]
    motif = constant_scan([record], {'QU0491': 'Inkawasi'}, np.random.default_rng(3), 99)['supported'][0]
    assert (motif['constant'], motif['constant_slot'], motif['support']) == (46, 3, 7)
    assert motif['constant_slot_occurrences'] == 9
    assert motif['examples'][0]['positions'] == [67, 68, 69]
    assert motif['counterexamples'][0]['values'] == [2430, 2300, 46]
    assert motif['p_circular'] == pytest.approx(1 / 841)
