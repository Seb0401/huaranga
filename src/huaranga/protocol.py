"""Search for candidate organizing protocols around the official Huánuco blocks."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import file_digest
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from .genome.alignment import groups
from .genome.families import families, kh_ids
from .genome.loader import load_cords, load_inventory
from .genome.model import Cord, Record
from .genome.model_reference import BLOCKS, reference_record
from .genome.stats import empirical_p


# Indices assign groups in physical order to A1,A2,A3,B1,B2,B3. A and B
# are mathematical labels; both assignments to the reference shares are tried.
LAYOUTS = {
    'cierres_al_final': (0, 1, 4, 2, 3, 5),
    'bloques_en_serie': (0, 1, 2, 3, 4, 5),
    'alternancia_por_rol': (0, 2, 4, 1, 3, 5),
}
FEATURES = ('proporciones', 'anclas', 'orden', 'forma')
WEIGHTS = (.35, .30, .20, .15)
POLICIES = {
    'protocolo': (WEIGHTS, 1.),
    'solo_proporciones': ((1., 0., 0., 0.), 0.),
    'solo_forma': ((0., 0., 0., 1.), 0.),
    'sin_anclas': ((.50, 0., .28, .22), 1.),
    'anclas_reforzadas': ((.25, .45, .15, .15), 1.),
    'sin_penalizacion': (WEIGHTS, 0.),
    'doble_penalizacion': (WEIGHTS, 2.),
}
NULLS = ('mismo_tamano', 'paquetes_de_tres', 'paquetes_de_seis')
PRIMARY = ('protocolo', 'solo_proporciones')


@dataclass(frozen=True)
class Unit:
    number: int
    group_id: int | None
    cords: tuple[Cord, ...]
    total: int | None


def units(record: Record) -> list[Unit]:
    return [Unit(i, part[0].group_id, part, sum(c.value for c in part)
                 if part[0].group_id and all(c.observed for c in part) else None)
            for i, part in enumerate(groups(record))]


def reference() -> dict:
    record = reference_record()
    observed = units(record)
    blocks = {}
    for name in ('state', 'local'):
        selected = set(BLOCKS[name])
        blocks[name] = [u for u in observed if all(c.recorded_order in selected for c in u.cords)]
        assert {c.recorded_order for u in blocks[name] for c in u.cords} == selected
    a, b = (tuple(u.total for u in block) for block in blocks.values())
    return {"quipu_id": record.quipu_id,
            "subtotals": {'state': a, 'local': b},
            "totals": {'state': sum(a), 'local': sum(b)},
            "shared": {"roles_per_block": [len(a), len(b)],
                       "descending": [a[0] > a[1] > a[2], b[0] > b[1] > b[2]],
                       "equal_by_role": [x == y for x, y in zip(a, b)],
                       "unit_sizes": {name: [len(u.cords) for u in block] for name, block in blocks.items()}},
            "blocks": {name: [asdict(u) for u in block] for name, block in blocks.items()},
            "excluded_orders": BLOCKS['excluded']}


REFERENCE = reference()
TARGET = np.array(REFERENCE['subtotals']['state'] + REFERENCE['subtotals']['local'], dtype=float)
TARGET /= TARGET.sum()


@dataclass(frozen=True)
class Windows:
    indices: np.ndarray
    layouts: np.ndarray
    gaps: np.ndarray

    @property
    def cost(self) -> np.ndarray:
        return .025 * self.gaps + .025 * (self.layouts != 0)


def windows(size: int, gap_limit: int = 2) -> Windows:
    choices, layouts, gaps = [], [], []
    for start in range(size - 5):
        for tail in combinations(range(start + 1, min(start + 6 + gap_limit, size)), 5):
            physical = (start, *tail)
            for label, layout in enumerate(LAYOUTS.values()):
                choices.append([physical[i] for i in layout])
                layouts.append(label)
                gaps.append(physical[-1] - start - 5)
    return Windows(np.asarray(choices, dtype=np.int32).reshape(-1, 6), np.array(layouts), np.array(gaps))


def _evaluate(totals: np.ndarray, sizes: np.ndarray, choices: Windows):
    values = totals[:, choices.indices]
    n_cords = sizes[:, choices.indices]
    # Require measured groups and coarse structural agreement. Allow one single
    # opening/middle and closing groups of up to three; score those deviations.
    opening = n_cords[..., [0, 1, 3, 4]] >= 2
    closing = n_cords[..., [2, 5]] == 1
    valid = ((values > 0).all(axis=-1) & (opening.sum(axis=-1) >= 3)
             & (n_cords[..., [2, 5]] <= 3).all(axis=-1))
    shares = values / np.maximum(values.sum(axis=-1, keepdims=True), 1)
    proportions = 1 - .5 * np.minimum(np.abs(shares - TARGET).sum(axis=-1),
                                       np.abs(shares - np.roll(TARGET, 3)).sum(axis=-1))
    a, b = values[..., [0, 2]], values[..., [3, 5]]
    matches = a == b
    anchors = (.5 * matches.mean(axis=-1) + .5 *
               (np.minimum(a, b) / np.maximum(np.maximum(a, b), 1)).mean(axis=-1))
    comparisons = values[..., [0, 1, 3, 4]] > values[..., [1, 2, 4, 5]]
    order = comparisons.mean(axis=-1)
    shape = (opening.sum(axis=-1) + closing.sum(axis=-1)) / 6
    strict = (valid & matches.all(axis=-1) & comparisons.all(axis=-1) & (values[..., 1] != values[..., 4])
              & opening.all(axis=-1) & closing.all(axis=-1))
    return (proportions, anchors, order, shape), valid, strict


def search(totals: np.ndarray, sizes: np.ndarray, choices: Windows, policies: tuple[str, ...]) -> dict:
    """Same complete optimizer for the recorded sequence and every null draw."""
    features, valid, strict = _evaluate(totals, sizes, choices)
    details = {'eligible': valid.sum(axis=-1), 'strict_count': strict.sum(axis=-1),
               'strict_first': strict.argmax(axis=-1), 'best': {}}
    for name in policies:
        weights, penalty = POLICIES[name]
        points = sum(weight * component for weight, component in zip(weights, features)) - penalty * choices.cost
        points = np.where(valid, points, -1.)
        best = points.argmax(axis=-1)
        details['best'][name] = (np.take_along_axis(points, best[:, None], axis=1)[:, 0], best)
    details['features'] = features
    return details


def permute(totals: np.ndarray, sizes: np.ndarray, rng, count: int, null: str):
    amounts = np.broadcast_to(totals, (count, len(totals))).copy()
    lengths = np.broadcast_to(sizes, amounts.shape)
    if null == 'mismo_tamano':
        for size in np.unique(sizes[totals > 0]):
            idx = np.flatnonzero((totals > 0) & (sizes == size))
            amounts[:, idx] = rng.permuted(amounts[:, idx], axis=1)
        return amounts, lengths
    width = 3 if null == 'paquetes_de_tres' else 6
    original = np.arange(len(totals))
    ordering = np.empty_like(amounts, dtype=int)
    for row, phase in zip(ordering, rng.integers(0, width, count)):
        cuts = np.arange(phase or width, len(totals), width)
        packets = np.split(original, cuts)
        row[:] = np.concatenate([packets[i] for i in rng.permutation(len(packets))])
    return totals[ordering], sizes[ordering]


def _key(row):
    return row['quipu_id'], row['record_index']


def _one_per_family(rows, value):
    seen, chosen = set(), []
    for row in sorted(rows, key=lambda row: (-value(row), _key(row))):
        if row['family'] not in seen:
            seen.add(row['family'])
            chosen.append(row)
    return chosen


def _evidence(units, choices, index, features):
    ids = choices.indices[index].tolist()
    physical = sorted(ids)
    used = [units[i] for i in ids]
    a, b, c, x, y, z = (u.total for u in used)
    shares = np.array((a, b, c, x, y, z)) / sum((a, b, c, x, y, z))
    swapped = np.abs(shares - np.roll(TARGET, 3)).sum() < np.abs(shares - TARGET).sum()
    shared = (a == x, c == z, b != y, a > b > c, x > y > z)
    return {'layout': tuple(LAYOUTS)[choices.layouts[index]], 'gap_count': int(choices.gaps[index]),
            'penalty': float(choices.cost[index]), 'dimensions': dict(zip(FEATURES, features)),
            'reference_assignment': {'A': 'local' if swapped else 'state', 'B': 'state' if swapped else 'local'},
            'groups': [asdict(u) for u in used],
            'skipped': [asdict(units[i]) for i in range(physical[0], physical[-1] + 1) if i not in physical],
            'unassigned_groups': len(units) - len(ids),
            'unassigned_cords_level1': sum(len(u.cords) for u in units if u.number not in ids),
            'checks': dict(zip(('inicio_igual', 'cierre_igual', 'intermedio_distinto',
                                'bloque_A_desciende', 'bloque_B_desciende'), shared))}


def _numbers(items):
    return np.array([u.total if u.total is not None else -1 for u in items]), np.array([len(u.cords) for u in items])


def controls():
    items = units(reference_record())
    totals, sizes = _numbers(items)
    symmetric = totals.copy()
    symmetric[3] = totals[1]
    result = {}
    for name, sums, lengths in (('oficial', totals, sizes), ('escala_por_tres', totals * 3, sizes),
                               ('orden_invertido', totals[::-1], sizes[::-1]),
                               ('intermedios_identicos', symmetric, sizes),
                               ('cantidades_planas', np.full(len(totals), 360), sizes)):
        fit = search(sums[None], lengths[None], windows(len(items)), ('protocolo',))
        result[name] = {'score': float(fit['best']['protocolo'][0][0]), 'strict': int(fit['strict_count'][0])}
    return result


def missing_group_sensitivity(record: Record, evidence: dict) -> list[dict]:
    """Hide each used group in turn and optimize again over the whole record."""
    items = units(record)
    totals, sizes = _numbers(items)
    selected = [group['number'] for group in evidence['groups']]
    trials = np.broadcast_to(totals, (len(selected), len(totals))).copy()
    trials[np.arange(len(selected)), selected] = -1
    windows_ = windows(len(items))
    scores, _ = search(trials, np.broadcast_to(sizes, trials.shape), windows_, ('protocolo',))['best']['protocolo']
    return [{'hidden_group': items[i].group_id, 'score': float(s) if s >= 0 else None}
            for i, s in zip(selected, scores)]


def _holm(pvalues):
    pvalues = np.asarray(pvalues)
    order = pvalues.argsort()
    adjusted = np.empty(len(order))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(pvalues[order] * np.arange(len(order), 0, -1)))
    return adjusted.tolist()


def _group_results(db, seed, n):
    records = load_cords(db)
    inventory = load_inventory(db)
    family_map = families(inventory)
    results, rejections = [], Counter()
    simulated = {null: {} for null in NULLS}
    for key, record in sorted(records.items()):
        if key[0] == 'QU1001':
            continue
        items = units(record)
        totals, sizes = _numbers(items)
        usable = totals > 0
        if usable.sum() < 6:
            rejections['menos_de_seis_grupos_medidos'] += 1
            continue
        if (sizes[usable] >= 2).sum() < 3 or (sizes[usable] <= 3).sum() < 2:
            rejections['tamanos_incompatibles'] += 1
            continue
        choices = windows(len(items))
        observed = search(totals[None], sizes[None], choices, tuple(POLICIES))
        family = family_map[key[0]]
        if observed['eligible'][0] == 0:
            rejections['sin_ventana_admisible_en_orden_original'] += 1
        else:
            focus = observed['best']['protocolo'][1][0]
            row = {'quipu_id': key[0], 'record_index': key[1], 'family': family, 'kh_ids': kh_ids(inventory[key[0]]),
                   'provenance': inventory[key[0]].get('provenance'), 'windows': int(observed['eligible'][0]),
                   'positive_groups': int(usable.sum()), 'groups': len(items),
                   'unknown_value_cords': sum(not c.observed for c in record.top_level),
                   'strict_count': int(observed['strict_count'][0]),
                   'scores': {k: float(pair[0][0]) for k, pair in observed['best'].items()},
                   'evidence': _evidence(items, choices, focus, [float(f[0, focus]) for f in observed['features']])}
            if row['strict_count']:
                i = observed['strict_first'][0]
                row['strict_evidence'] = _evidence(items, choices, i, [float(f[0, i]) for f in observed['features']])
            results.append(row)
        # Use the same random draws for members of the same family when their
        # layouts agree. Maximize over each family in each replicate.
        for j, null in enumerate(NULLS):
            rng = np.random.default_rng([seed, int(family[2:]), j])
            a, b = permute(totals, sizes, rng, n, null)
            family_null = simulated[null].setdefault(family, np.full((3, n), -1.))
            for first in range(0, n, 24):
                sl = slice(first, first + 24)
                fit = search(a[sl], b[sl], choices, PRIMARY)
                draws = np.stack([fit['best'][k][0] for k in PRIMARY] + [fit['strict_count'] > 0])
                family_null[:, sl] = np.maximum(family_null[:, sl], draws)
    return records, inventory, results, simulated, rejections


def experiment(db: Path, previous: Path, reverse: Path, out: Path, seed: int, permutations: int):
    from .protocol_report import write_report

    if (out / 'experimentos.json').resolve() in (previous.resolve(), reverse.resolve()):
        raise ValueError('El experimento necesita una carpeta distinta de Genome Engine y Reverse Engine')
    with db.open('rb') as handle:
        digest = file_digest(handle, 'sha256').hexdigest()
    old, expressions = (json.loads(path.read_text(encoding='utf8')) for path in (previous, reverse))
    if old['sqlite_sha256'] != digest or expressions['sqlite_sha256'] != digest:
        raise ValueError('El ranking, las expresiones y la nueva búsqueda deben usar el mismo corpus')
    records, inventory, rows, simulated, excluded = _group_results(db, seed, permutations)
    ranks = {p: _one_per_family(rows, lambda row, p=p: row['scores'][p]) for p in POLICIES}
    leading = ranks['protocolo'][:6]
    if len(leading) < 6:
        raise ValueError('La comparación del corte requiere seis familias evaluables')
    for row in leading:
        row['missing_group_sensitivity'] = missing_group_sensitivity(records[_key(row)], row['evidence'])
    foci = {r['quipu_id'] for r in leading[:5]}
    prior = {r['quipu_id'] for r in old['top'][:5]}
    strict = _one_per_family([r for r in rows if r['strict_count']], lambda r: r['scores']['protocolo'])
    null_report, tests = {}, []
    exclusions = {r['family'] for r in rows if str(r['provenance'] or '').casefold() in ('incahuasi', 'puruchuco')}
    for name, per_family in simulated.items():
        matrix = np.stack(list(per_family.values()))
        fifth = np.partition(matrix[:, :2, :], -5, axis=0)[-5]
        counts = (matrix[:, 2, :] > 0).sum(axis=0)
        strongest = matrix[:, 0, :].max(axis=0)
        summaries = {}
        for k, metric, draws in zip((*PRIMARY, 'motivo_estricto'),
                                    [ranks[p][4]['scores'][p] for p in PRIMARY] + [len(strict)],
                                    (*fifth, counts)):
            summaries[k] = {'observed': metric, 'null_mean': float(draws.mean()),
                            'p': empirical_p(metric - 1e-12, draws), 'null': draws.tolist()}
            tests.append(summaries[k])
        reduced = [r for r in ranks['protocolo'] if r['family'] not in exclusions]
        no_archives = np.stack([mat[0] for f, mat in per_family.items() if f not in exclusions])
        summaries['sin_archivos_documentados'] = {'observed': reduced[4]['scores']['protocolo'],
                'p_exploratorio': empirical_p(reduced[4]['scores']['protocolo'] - 1e-12,
                                               np.partition(no_archives, -5, axis=0)[-5])}
        null_report[name] = summaries
        for row in leading:
            row.setdefault('validation', {})[name] = {
                'family_search_p': empirical_p(row['scores']['protocolo'] - 1e-12, per_family[row['family']][0]),
                'joint_null_max_p': empirical_p(row['scores']['protocolo'] - 1e-12, strongest)}
    for row, q in zip(tests, _holm([row['p'] for row in tests])):
        row['p_holm'] = q

    old_positions = [r['quipu_id'] for r in old['top'][:6]]
    by_old = {r['quipu_id']: r for r in sorted(rows, key=lambda row: -row['scores']['protocolo'])[::-1]}
    exp_eval = {name: {'n': test['test'], **{k: test['methods'][k]
                 for k in ('PROGRAMA_MDL', 'REGLA_SIN_GUARDA')}}
                for name, test in expressions['tests'].items() if test['test']}
    data = {'sqlite_sha256': digest, 'seed': seed, 'replicates': permutations, 'reference': REFERENCE,
            'controls': controls(), 'coverage': {'inventory': len(inventory), 'records': len(records),
            'eligible_records': len(rows), 'eligible_pieces': len({_key(r)[0] for r in rows}),
            'families': len(ranks['protocolo']), 'windows': sum(r['windows'] for r in rows), 'exclusions': dict(excluded)},
            'original_top': old_positions, 'original_overlap': len(prior & foci),
            'policy_rankings': {p: {'top': [r['quipu_id'] for r in rank[:6]],
                 'overlap': len(foci & {r['quipu_id'] for r in rank[:5]})} for p, rank in ranks.items()},
            'nulls': null_report, 'strict': strict, 'leading': leading,
            'original_candidates': [{'quipu_id': q, 'protocol': by_old.get(q)} for q in old_positions],
            'ranking': [{k: r[k] for k in ('quipu_id', 'record_index', 'family', 'kh_ids', 'provenance', 'scores', 'windows', 'strict_count')}
                        for r in sorted(rows, key=lambda r: (-r['scores']['protocolo'], _key(r)))],
            'expression_baselines': exp_eval}
    write_report(out, data, records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path('data/quipus.sqlite'))
    parser.add_argument('--ranking', type=Path, default=Path('results/genome/experimentos.json'))
    parser.add_argument('--reverse', type=Path, default=Path('results/genome/reverse/experimentos.json'))
    parser.add_argument('--out', type=Path, default=Path('results/genome/protocolo'))
    parser.add_argument('--seed', type=int, default=20261128)
    parser.add_argument('--permutations', type=int, default=999)
    args = parser.parse_args()
    if args.permutations <= 0:
        parser.error('--permutations debe ser positivo')
    experiment(args.db, args.ranking, args.reverse, args.out, args.seed, args.permutations)
