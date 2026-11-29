"""Tests del motor. Los que usan la base real se saltan si no está disponible."""

import numpy as np
import pytest

from huaranga.motor.align import Weights, align, record_seq
from huaranga.motor.load import find_db, get_record, load_records
from huaranga.motor.nulls import benjamini_hochberg, empirical_p, null_scores
from huaranga.motor.protocol import HUANUCO_CANONICO as M
from huaranga.motor.sums import find_sum_relations, sum_depth


@pytest.fixture(scope="module")
def records():
    try:
        return load_records(find_db())
    except FileNotFoundError:
        pytest.skip("quipus.sqlite no disponible")


# --- modelo -----------------------------------------------------------------

def test_modelo_canonico():
    assert len(M.cords) == 23
    assert [len(i) for _, i, _ in M.blocks()] == [6, 15, 2]
    assert [s for _, _, s in M.blocks()] == [1500, 1380, 1000]  # 1380: discrepancia documentada
    cats = {name: s for name, _, s in M.categories()}
    assert cats["Cuzco 800"] == 800 and cats["Yanaconas 300"] == 300 and cats["Mitmas 400"] == 400
    assert M.boundaries.tolist().count(True) == 3


# --- datos reales (guía oficial) -----------------------------------------------

def test_kh0002_como_la_guia(records):
    r = get_record(records, "KH0002")
    assert r.key == "QU0001/KH0002"
    assert len(r.cords) == 31
    assert r.level_counts == {1: 14, 2: 16, 3: 1}
    p2 = r.pendants[1]
    assert p2.value == 39 and [c.value for c in p2.children] == [2, 1]
    assert {c.order for c in r.pendants if c.classification == "T"} == {7, 14}


def test_vacio_no_es_cero(records):
    for r in records[:50]:
        for c in r.cords:
            if c.value_status != "available":
                assert c.value is None


def test_sumas_kh0002(records):
    r = get_record(records, "KH0002")
    rels = find_sum_relations(r)
    desc = [x.describe() for x in rels]
    assert any("= 101" in d and "#7" in d for d in desc), desc
    # ningún tramo cruza una cuerda superior
    for x in rels:
        assert not any(p.is_top for p in x.parts)


def test_sum_depth_encadenado():
    from huaranga.motor.load import Cord, Record
    mk = lambda cid, lvl, o, v, parent=None: Cord(cid, lvl, o, v, "available", "W", "complete",
                                                   parent, None, 1, 0.0)
    cords = [mk("a", 1, 1, 30), mk("b", 2, 1, 20, "a"), mk("c", 2, 2, 10, "a"),
             mk("d", 3, 1, 15, "b"), mk("e", 3, 2, 5, "b")]
    rels = find_sum_relations(Record("QX", 1, None, None, None, None, None, cords))
    # a = b + c  y  b = d + e  → suma de sumas, profundidad 2
    assert {r.total.cord_id for r in rels if r.kind == "children"} == {"a", "b"}
    assert sum_depth(rels) == 2


# --- alineamiento ----------------------------------------------------------------

def test_modelo_contra_si_mismo():
    a = align(M, M.to_record())
    assert a.norm == pytest.approx(1.0)
    assert a.count("exact") == 23 and a.scale == 1.0


def test_invariancia_de_escala_pachaca():
    a = align(M, M.to_record(scale=10))
    assert a.scale == 10
    assert a.norm > 0.9


def test_escala_chunka_pierde_informacion():
    # 40/100 = 0.4 no es un número de nudos: a 1/100 el modelo no es representable.
    a = align(M, M.to_record(scale=100))
    assert a.scale == 100
    assert a.norm < 0.6


def test_control_positivo_con_ruido_es_significativo():
    rng = np.random.default_rng(7)
    syn = M.to_record(scale=10, rng=rng, noise=0.2, missing=0.1)
    a = align(M, syn)
    ns = null_scores(M, record_seq(syn), 199, rng)
    assert a.norm > 0.5
    assert empirical_p(a.score, ns) <= 0.01


def test_vacio_no_suma_puntos():
    syn = M.to_record()
    for c in syn.pendants:
        c.value, c.value_status = None, "no_knots"
    a = align(M, syn)
    assert a.count("exact") == 0


def test_bh():
    q = benjamini_hochberg(np.array([0.01, 0.02, 0.03, 0.5, np.nan]))
    assert np.isnan(q[-1])
    assert q[0] == pytest.approx(0.04) and q[3] == pytest.approx(0.5)


# --- modelo señuelo (N2) -----------------------------------------------------------

def test_senuelos_conservan_valores_y_pares():
    from huaranga.motor.nulls import decoy_models
    D = decoy_models(M.values, 200, np.random.default_rng(0))
    assert all(sorted(row) == sorted(M.values) for row in D)
    # 400·400, 150·150, 200·200, 500·500 y la racha de 40 se mueven juntas
    pairs = lambda v: int(np.sum(v[1:] == v[:-1]))
    assert np.mean([pairs(r) for r in D]) >= pairs(M.values) - 1.5
    assert not all((row == M.values).all() for row in D)


def test_senuelo_detecta_el_modelo_real():
    from huaranga.motor.nulls import decoy_scores
    rng = np.random.default_rng(3)
    syn = M.to_record(scale=10, rng=rng, noise=0.2)
    a = align(M, syn)
    assert empirical_p(a.score, decoy_scores(M, record_seq(syn), 199, rng)) <= 0.01
