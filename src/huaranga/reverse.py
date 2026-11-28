"""Infer a small, testable arithmetic program from catalogued quipu cords."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from hashlib import file_digest
import json
from math import log2
from pathlib import Path

import numpy as np

from .genome.alignment import groups
from .genome.families import families, kh_ids
from .genome.loader import load_cords, load_inventory
from .genome.model import Cord, Record
from .genome.model_reference import BLOCKS, block_sums, reference_record
from .genome.stats import benjamini_hochberg, empirical_p
from .genome.validation import arithmetic_links


@dataclass(frozen=True)
class Triplet:
    cords: tuple[Cord, Cord, Cord]
    family: str

    @property
    def visible(self) -> tuple[int, int]:
        left, _, right = self.cords
        return int(left.value), int(right.value)

    @property
    def target(self) -> int:
        return int(self.cords[1].value)


def intermediate(record: Record, catalogue: dict, family: str) -> dict:
    ids = {c.cord_id for c in record.cords}
    return {"quipu_id": record.quipu_id, "record_index": record.record_index,
            "kh_ids": kh_ids(catalogue), "provenance": catalogue.get('provenance'),
            "alias": catalogue.get('alias'), "museum": catalogue.get('museum'),
            "family": family, "catalogue_image": catalogue.get('image_url'),
            "observation_status": 'catalogued_cords' if record.cords else 'no_catalogued_cords',
            "cords": [asdict(cord) for cord in record.cords],
            "top_level_runs": [{"group_id": part[0].group_id,
                                "cord_ids": [cord.cord_id for cord in part]}
                               for part in groups(record)],
            "unresolved_parent_ids": sorted({cord.parent_cord_id for cord in record.cords
                                            if cord.parent_cord_id and cord.parent_cord_id not in ids})}


def triplets(record: Record, family: str) -> list[Triplet]:
    return [Triplet(part, family) for part in groups(record)
            if len(part) == 3 and part[0].group_id
            and all(c.observed and c.value > 0 for c in part)]


# Each expression is a candidate rule for the withheld second slot. Negative
# results, noninteger quotients and inapplicable rules remain unresolved.
EXPRESSIONS = {
    'DIFF(1, 3)': lambda a, c: a - c,
    'DIFF(3, 1)': lambda a, c: c - a,
    'SUM(1, 3)': lambda a, c: a + c,
    'PAIR(1)': lambda a, c: a,
    'PAIR(3)': lambda a, c: c,
    'RATIO(1, 3)': lambda a, c: a // c if a % c == 0 else 0,
    'RATIO(3, 1)': lambda a, c: c // a if c % a == 0 else 0,
}
ARITHMETIC = tuple(EXPRESSIONS)[:3]
MIXTURES = (.5, .75, .9, .97)


@dataclass(frozen=True)
class Rule:
    operation: str
    guard: tuple[int, int] | None = None

    def predict(self, visible: tuple[int, int]) -> int | None:
        if self.guard is not None and visible[self.guard[0]] != self.guard[1]:
            return None
        result = EXPRESSIONS[self.operation](*visible)
        return result if result > 0 else None

    def pseudocode(self) -> str:
        condition = '' if self.guard is None else f'if cord[{(1, 3)[self.guard[0]]}] == {self.guard[1]}: '
        return f'{condition}cord[2] = {self.operation}'


@dataclass(frozen=True)
class Fit:
    rule: Rule | None
    weight: float
    model_bits: float
    data_bits: float
    hits: int

    @property
    def bits(self) -> float:
        return self.model_bits + self.data_bits


def gamma_bits(value: int) -> int:
    return 2 * value.bit_length() - 1


def background_probability(y: int, counts: Counter) -> float:
    # One prior observation distributed under a complete Elias-gamma code.
    return (counts[y] + 2. ** -gamma_bits(y)) / (counts.total() + 1)


def probability(y: int, guess: int | None, background: float, weight: float) -> float:
    return background if guess is None else (1 - weight) * background + weight * (guess == y)


def _fit(rule: Rule, train: list[Triplet], background: list[float], model_bits: float) -> Fit:
    predictions = [rule.predict(row.visible) for row in train]
    successes = sum(guess == row.target for row, guess in zip(train, predictions))
    bits, weight = min((sum(-log2(probability(row.target, guess, prior, weight))
                            for row, guess, prior in zip(train, predictions, background)), weight)
                       for weight in MIXTURES)
    return Fit(rule, weight, model_bits, bits, successes)


def synthesize(train: list[Triplet]) -> tuple[list[Fit], Fit | None, Counter]:
    if not train:
        raise ValueError('No hay tripletas utilizables para entrenar')
    counts = Counter(row.target for row in train)
    priors = [background_probability(row.target, counts) for row in train]
    background = Fit(None, 0., 1., sum(-log2(prior) for prior in priors), max(counts.values()))
    base_bits = 2 + log2(len(EXPRESSIONS)) + log2(len(MIXTURES))
    fits = [_fit(Rule(op), train, priors, base_bits) for op in EXPRESSIONS]
    seen = Counter((i, value) for row in train for i, value in enumerate(row.visible))
    gated = [_fit(Rule(op, (slot, value)), train, priors, base_bits + 1 + gamma_bits(value))
             for (slot, value), occurrences in sorted(seen.items()) if occurrences >= 2
             for op in ARITHMETIC]
    # Adaptation of Genome Engine's support-count selector restricted to visible
    # constants. The probability weight is fitted identically for both methods.
    fixed = max(gated, key=lambda fit: (fit.hits, -fit.bits), default=None)
    return sorted([background, *fits, *gated], key=lambda fit: (fit.bits, -fit.hits)), fixed, counts


def _eval(train: list[Triplet], test: list[Triplet], rng, permutations: int) -> dict:
    fits, fixed, counts = synthesize(train)
    best = fits[0]
    report = {"train": len(train), "test": len(test), "alternatives": len(fits),
              "training_pieces": sorted({row.cords[1].quipu_id for row in train}),
              "test_pieces": sorted({row.cords[1].quipu_id for row in test}),
              "training_families": sorted({row.family for row in train}),
              "test_families": sorted({row.family for row in test}),
              "top_programs": [{"program": f.rule.pseudocode() if f.rule else 'FRECUENCIA',
                                "bits": f.bits, "model_bits": f.model_bits,
                                "mixture_weight": f.weight, "train_hits": f.hits}
                               for f in fits[:5]]}
    if not test:
        return report
    truth = np.array([row.target for row in test])
    mode = min(counts, key=lambda y: (-counts[y], y))
    estimates, results = {}, {}
    simple = max((fit for fit in fits if fit.rule and fit.rule.guard is None
                  and fit.rule.operation in ARITHMETIC), key=lambda fit: (fit.hits, -fit.bits))
    for label, fit in (('FRECUENCIA', None), ('CONSTANTE_GENOME', fixed),
                       ('REGLA_SIN_GUARDA', simple), ('PROGRAMA_MDL', best)):
        raw = [fit.rule.predict(row.visible) if fit and fit.rule else None for row in test]
        point = np.array([mode if guess is None else guess for guess in raw])
        estimates[label] = point
        rule_hits = sum(guess == row.target for guess, row in zip(raw, test))
        results[label] = {"program": fit.rule.pseudocode() if fit and fit.rule else 'FRECUENCIA',
                          "hits": int((point == truth).sum()), "rule_hits": rule_hits,
                          "applied": sum(guess is not None for guess in raw),
                          "mean_bits": float(np.mean([-log2(probability(row.target, guess,
                              background_probability(row.target, counts), fit.weight if fit else 0.))
                              for row, guess in zip(test, raw)]))}
    report['methods'] = results

    partitions = defaultdict(list)
    family_indices = defaultdict(list)
    for i, row in enumerate(test):
        cord = row.cords[1]
        partitions[(cord.quipu_id, cord.record_index)].append(i)
        family_indices[row.family].append(i)
    fixed_point, mdl_point = estimates['CONSTANTE_GENOME'], estimates['PROGRAMA_MDL']
    weights = np.zeros(len(test))
    for idx in family_indices.values():
        weights[idx] = 1 / len(idx) / len(family_indices)
    advantage = (mdl_point == truth).astype(int) - (fixed_point == truth)
    observed = advantage @ weights
    report['mdl_gain_family_mean'] = float(observed)
    if len(family_indices) > 1:
        family_gain = np.array([advantage[idx].mean() for idx in family_indices.values()])
        boot = rng.choice(family_gain, (permutations, len(family_gain)), replace=True).mean(axis=1)
        report['family_ci95'] = np.quantile(boot, [.025, .975]).tolist()
    for null_kind in ('permutado', 'circular'):
        null = np.zeros(permutations)
        for idx in partitions.values():
            y = truth[idx]
            if null_kind == 'circular':
                offsets = rng.integers(len(idx), size=permutations)
                draws = y[(offsets[:, None] + np.arange(len(idx))) % len(idx)]
            else:
                draws = rng.permuted(np.broadcast_to(y, (permutations, len(idx))), axis=1)
            gains = (mdl_point[idx] == draws).astype(int) - (fixed_point[idx] == draws)
            null += (gains * weights[idx]).sum(axis=1)
        report[f'p_{null_kind}'] = empirical_p(float(observed) - 1e-12, null)
    report['verification'] = [{"phase": 'holdout', "quipu_id": row.cords[1].quipu_id,
                               "record_index": row.cords[1].record_index, "cord_ids": [c.cord_id for c in row.cords],
                               "positions": [c.recorded_order for c in row.cords], "values": [c.value for c in row.cords],
                               "prediction": best.rule.predict(row.visible) if best.rule else None,
                               "frequency_fallback": mode, "family": row.family}
                              for row in test]
    by_operand = defaultdict(lambda: [0, 0])
    for row in report['verification']:
        cell = by_operand[row['values'][2]]
        cell[0] += row['prediction'] == row['values'][1]
        cell[1] += 1
    report['by_third_value'] = {k: {"exact_arithmetic": hit, "examined": n}
                                for k, (hit, n) in sorted(by_operand.items())}
    if best.rule:
        report['support'] = [{"phase": 'train', "quipu_id": row.cords[1].quipu_id,
                              "record_index": row.cords[1].record_index, "cord_ids": [c.cord_id for c in row.cords],
                              "positions": [c.recorded_order for c in row.cords],
                              "values": [c.value for c in row.cords]}
                             for row in train if best.rule.predict(row.visible) == row.target]
    return report


def operations(record: Record, eligible_orders: set[int] | None = None) -> dict:
    """Extract directly checkable relations without assigning historical roles."""
    observed = lambda c: c.observed and (eligible_orders is None or c.recorded_order in eligible_orders)
    out = {name: [] for name in ('GROUP', 'PAIR', 'REPEAT', 'RATIO', 'SUM', 'DIFF', 'TOTAL')}
    for part in groups(record):
        if not part[0].group_id or (eligible_orders is not None and
                                  not all(c.recorded_order in eligible_orders for c in part)):
            continue
        if len(part) >= 2:
            out['GROUP'].append([c.cord_id for c in part])
        for lag, name in ((1, 'PAIR'), (2, 'REPEAT')):
            for a, b in zip(part, part[lag:]):
                if observed(a) and observed(b):
                    if a.value == b.value:
                        out[name].append([a.cord_id, b.cord_id])
                    if lag == 1 and max(a.value, b.value) == 2 * min(a.value, b.value) > 0:
                        out['RATIO'].append([a.cord_id, b.cord_id])
        if len(part) == 3 and all(observed(c) and c.value > 0 for c in part):
            a, b, c = part
            if b.value == a.value + c.value:
                out['SUM'].append([a.cord_id, b.cord_id, c.cord_id])
            if b.value == abs(a.value - c.value):
                out['DIFF'].append([a.cord_id, b.cord_id, c.cord_id])
    for label, matches in arithmetic_links(record).items():
        if label in ('total anterior', 'total posterior'):
            out['TOTAL'].extend([c.cord_id for c in match] for match in matches
                                if all(observed(c) for c in match)
                                and sum(c.value for c in match[:-1]) == match[-1].value)
    return out


def experiment(db: Path, out: Path, ranking: Path, seed: int, permutations: int):
    from .reverse_report import write_report

    if (out / 'experimentos.json').resolve() == ranking.resolve():
        raise ValueError('El informe de reconstrucción requiere una carpeta distinta del ranking de Genome Engine')
    with db.open('rb') as handle:
        digest = file_digest(handle, 'sha256').hexdigest()
    with ranking.open(encoding='utf-8') as handle:
        existing = json.load(handle)
    if existing['sqlite_sha256'] != digest:
        raise ValueError('El ranking de Genome Engine y el SQLite corresponden a corpus distintos')
    leading = existing['top'][:5]
    inventory = load_inventory(db)
    records = load_cords(db)
    family_map = families(inventory)
    cases = {key: triplets(records[key], family_map[key[0]]) for key in sorted(records)
             if key[0] in family_map and key[0] != 'QU1001'}
    eligible = {key: rows for key, rows in cases.items() if len(rows) >= 3}
    focus = ('QU0491', 1)
    ink = family_map[focus[0]]
    archive = [row for rows in eligible.values() for row in rows if row.family == ink]
    external = [row for key, rows in eligible.items() for row in rows
                if family_map[key[0]] != ink and inventory[key[0]].get('provenance')]
    focal = eligible[focus]
    cutoff = len(focal) // 2
    assays = {'fuera_de_inkawasi': (archive, external),
              'quipu_retenido_en_inkawasi': ([row for row in archive if row.cords[1].quipu_id != focus[0]], focal),
              'tramo_final_qu0491': (focal[:cutoff], focal[cutoff:])}
    tests = {name: _eval(train, test, np.random.default_rng([seed, i]), permutations)
             for i, (name, (train, test)) in enumerate(assays.items())}
    p_keys = [(name, key) for name, item in tests.items() for key in ('p_permutado', 'p_circular') if key in item]
    pvals = np.array([tests[name][key] for name, key in p_keys])
    harm = (1. / np.arange(1, len(pvals) + 1)).sum()
    for (name, key), q in zip(p_keys, np.minimum(harm * benjamini_hochberg(pvals), 1.)):
        tests[name][key.replace('p_', 'q_by_')] = float(q)

    reference = reference_record()
    members = set(BLOCKS['state']) | set(BLOCKS['local'])
    ref = operations(reference, members)
    missing = sorted(inventory.keys() - {key[0] for key in records})
    result = {"sqlite_sha256": digest, "seed": seed, "replicates_per_null": permutations,
              "eligible_records": len(eligible), "records_audited": len(cases),
              "inventory_count": len(inventory), "catalogue_entries_without_cords": missing,
              "families": len({row.family for rows in eligible.values() for row in rows}),
              "claim_scope": {"observed": ['identificadores', 'órdenes', 'grupos', 'estados y valores catalogados'],
                              "inferred": ['pseudocódigo candidato', 'relaciones algebraicas'],
                              "verified": ['aciertos y errores con el valor central oculto'],
                              "historical_hypotheses": ['recuento', 'registro paralelo', 'ajuste administrativo'],
                              "unknowns": ['significado de los valores', 'dirección histórica de la operación',
                                           'transferencia a otros archivos']},
              "tests": tests, "historical_reference": {"quipu_id": 'QU1001', "source": 'https://hackatonquipu.com/bases#ficha-huanuco',
                "operations": ref, "TOTAL": {name: {"value": block_sums()[name],
                    "cord_ids": [c.cord_id for c in reference.top_level if c.recorded_order in BLOCKS[name]]}
                    for name in ('state', 'local')}},
              "top5": [{"quipu_id": row['quipu_id'], "record_index": row['record_index'], "ranking_position": position,
                        "operations": operations(records[row['quipu_id'], row['record_index']])}
                       for position, row in enumerate(leading, start=1)]}
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'ir.ndjson').open('w', encoding='utf-8') as handle:
        for key in sorted(records):
            record = records[key]
            row = intermediate(record, inventory.get(key[0], {}), family_map.get(key[0], key[0]))
            handle.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + '\n')
        for qid in missing:
            row = intermediate(Record(qid, 0, ()), inventory[qid], family_map[qid])
            row['record_index'] = None
            handle.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + '\n')
    write_report(out, result, records[focus], intermediate(records[focus], inventory[focus[0]], ink))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path('data/quipus.sqlite'))
    parser.add_argument('--ranking', type=Path, default=Path('results/genome/experimentos.json'))
    parser.add_argument('--out', type=Path, default=Path('results/genome/reverse'))
    parser.add_argument('--seed', type=int, default=20261128)
    parser.add_argument('--permutations', type=int, default=4999)
    args = parser.parse_args()
    if args.permutations < 1:
        parser.error('--permutations debe ser positivo')
    experiment(args.db, args.out, args.ranking, args.seed, args.permutations)
