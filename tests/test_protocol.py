from collections import Counter

import numpy as np
import pytest

from huaranga.protocol import PRIMARY, controls, permute, reference, search, windows


def test_reference_uses_official_assignments_and_is_scale_invariant():
    manifest = reference()
    assert manifest['subtotals'] == {'state': (800, 700, 500), 'local': (800, 580, 500)}
    assert manifest['totals'] == {'state': 2000, 'local': 1880}
    assert manifest['shared']['equal_by_role'] == [True, False, True]
    assert not ({22, 23, 24} & {cord['recorded_order'] for block in manifest['blocks'].values()
                               for unit in block for cord in unit['cords']})
    check = controls()
    assert check['oficial'] == check['escala_por_tres']
    assert check['oficial']['strict'] == 1
    assert check['cantidades_planas']['strict'] == check['orden_invertido']['strict'] == 0
    assert check['intermedios_identicos']['strict'] == 0


def test_optimizer_accepts_an_alternative_layout_and_rejects_missing_totals():
    # Same logical components in two successive complete three-part blocks.
    totals = np.array([[800, 700, 500, 800, 580, 500], [800, -1, 500, 800, 580, 500]])
    lengths = np.array([[2, 4, 1, 6, 9, 1]] * len(totals))
    choices = windows(6)
    fit = search(totals, lengths, choices, PRIMARY)
    assert fit['strict_count'].tolist() == [1, 0]
    assert fit['eligible'][1] == 0
    assert fit['best']['protocolo'][0][0] == pytest.approx(.975)
    np.testing.assert_equal(fit['best']['protocolo'][0][0],
                            search(totals[:1], lengths[:1], choices, PRIMARY)['best']['protocolo'][0][0])


@pytest.mark.parametrize('null', ('mismo_tamano', 'paquetes_de_tres', 'paquetes_de_seis'))
def test_null_preserves_group_packets_and_group_size_value_multiset(null):
    values = np.array([800, 700, 500, -1, 800, 580, 500, 12, 77, 91, 19, 20])
    sizes = np.array([2, 2, 1, 4, 4, 2, 1, 2, 1, 2, 4, 3])
    draws, draw_sizes = permute(values, sizes, np.random.default_rng(12), 12, null)
    original = Counter(zip(values, sizes))
    for v, s in zip(draws, draw_sizes):
        assert Counter(zip(v, s)) == original
        if null == 'mismo_tamano':
            assert list(s) == list(sizes)
            assert v[3] == -1
