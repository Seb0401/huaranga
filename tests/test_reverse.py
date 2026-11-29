from dataclasses import replace

import numpy as np

from huaranga.genome.model import Cord, Record
from huaranga.genome.model_reference import reference_record
from huaranga.reverse import Rule, Triplet, _eval, intermediate, operations, synthesize, triplets


def _triplet(i, values, family):
    cords = tuple(Cord(cord_id=f'{family}:{i}:{j}', quipu_id=family, record_index=1,
                       recorded_order=i * 3 + j, value=value, value_status='available',
                       color_pattern='W', color_status='complete', level=1, parent_cord_id=None,
                       classification=None, group_id=i + 1, group_spacing_cm=None)
                  for j, value in enumerate(values, 1))
    return Triplet(cords, family)


def test_program_learns_arithmetic_instead_of_freezing_one_operand():
    train = [_triplet(i, (120 + i * 53, 105 + i * 53 - i % 2, 15 + i % 2), 'train') for i in range(10)]
    fits, fixed, _ = synthesize(train)
    assert fits[0].rule == Rule('DIFF(1, 3)')
    assert fixed.rule.guard is not None
    test = [_triplet(0, (2214, 2168, 46), 'test'), _triplet(1, (2430, 2300, 46), 'test')]
    result = _eval(train, test, np.random.default_rng(4), 19)
    assert result['training_families'] == ['train']
    assert result['test_families'] == ['test']
    assert result['methods']['PROGRAMA_MDL']['rule_hits'] == 1
    assert result['methods']['CONSTANTE_GENOME']['rule_hits'] == 0
    assert [row['prediction'] for row in result['verification']] == [2168, 2384]


def test_intermediate_keeps_cord_identity_and_parent_relationships():
    record = reference_record()
    ir = intermediate(record, {'okr_ids': '[]'}, 'referencia')
    assert len(ir['cords']) == 28
    assert len(ir['top_level_runs']) == 7
    assert ir['unresolved_parent_ids'] == []
    sub = next(c for c in ir['cords'] if c['cord_id'] == 'huanuco:cord:3.1')
    assert sub['parent_cord_id'] == 'huanuco:cord:3'
    assert sub['recorded_order'] == 1


def test_missing_catalogued_value_does_not_become_a_triplet_or_prediction():
    three = _triplet(0, (9, 7, 2), 'fixture')
    a, b, c = three.cords
    incomplete = replace(b, value=None, value_status='no_knots')
    record = Record('fixture', 1, (a, incomplete, c))
    assert not triplets(record, 'fixture')
    assert not operations(record)['DIFF']
    assert intermediate(record, {'okr_ids': '[]'}, 'fixture')['cords'][1]['value'] is None
