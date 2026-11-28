"""Run the archaeological ranking, its controls, and the local evidence demo."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import replace
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np

from .genome.alignment import WEIGHTS, ROLES, align
from .genome.demo import build_demo
from .genome.families import families, kh_ids
from .genome.loader import load_cords, load_inventory
from .genome.model_reference import ADMINISTRATIVE_REFERENCE, block_sums, reference_record
from .genome.render import reconstruction
from .genome.stats import benjamini_hochberg
from .genome.validation import (arithmetic_links, arithmetic_validation, constant_scan,
                                discovery_validation, observations, prediction_validation)


CONTEXT = {
    "Inkawasi": "Archivo de almacenes estatales con evidencia contable. El contexto respalda un uso administrativo amplio.",
    "Pachacamac": "Procedencia de catálogo. La ficha usada para el ranking requiere corroboración del uso de la pieza.",
    "Ocucaje": "Procedencia de catálogo. La atribución de su función requiere evidencia arqueológica adicional.",
    "Huacho": "Procedencia de catálogo. La atribución de su función requiere evidencia arqueológica adicional.",
    "Ica": "Procedencia regional de catálogo. Falta contextualizar la función de la pieza.",
}


def _seed(seed: int, stream: int, record=None):
    identity = [int(record.quipu_id[2:]), record.record_index] if record else []
    return np.random.default_rng([seed, stream, *identity])


def _best_per_family(ranked, family_map):
    selected, seen = [], set()
    for record, match in ranked:
        family = family_map[record.quipu_id]
        if family not in seen:
            selected.append((record, match))
            seen.add(family)
    return selected


def _rank(records, seed, permutations, weights=None):
    ranked = [(record, match) for record in records
              if (match := align(record, _seed(seed, 0, record), permutations, weights)) is not None]
    return sorted(ranked, key=lambda item: (-item[1].score, item[0].quipu_id, item[0].record_index))


def _control(seed, permutations):
    reference = reference_record()
    scale = replace(reference, cords=tuple(replace(c, value=3 * c.value) for c in reference.cords))
    values = _seed(seed, 1).permutation([c.value for c in reference.top_level])
    scrambled = dict(zip((c.cord_id for c in reference.top_level), map(int, values)))
    changed = replace(reference, cords=tuple(replace(c, value=scrambled.get(c.cord_id, c.value))
                                             for c in reference.cords))
    controls = {}
    for label, record in (("réplica", reference), ("escala ×3", scale), ("orden de valores mezclado", changed)):
        result = align(record, _seed(seed, 2), permutations)
        controls[label] = {"score": result.score, "p_value": result.p_value}
    return controls


def _write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def _detection(kind, cords, rule, arithmetic, stats, boxes):
    return {"motif": kind, "rule": rule, "mathematical_evidence": arithmetic,
            "statistical_evidence": stats,
            "cords": [{"cord_id": c.cord_id, "position": c.recorded_order, "group_id": c.group_id,
                       "level": c.level, "value": c.value, "color": c.color_pattern,
                       "svg_box": boxes.get(c.cord_id)} for c in cords]}


def _counterexample(rows):
    orders = {}
    for row in rows:
        if row.a.quipu_id == "QU0450" and row.features[0]:
            key = (row.a.color_pattern, row.b.color_pattern)
            orders.setdefault(key, {})[row.label] = row
    for colors, pair in sorted(orders.items()):
        if len(pair) == 2:
            return {"colors": colors, "examples": [{"values": [row.a.value, row.b.value],
                     "positions": [row.a.recorded_order, row.b.recorded_order],
                     "cord_ids": [row.a.cord_id, row.b.cord_id]} for _, row in sorted(pair.items())]}
    return None


def run(db: Path, out: Path, seed: int, permutations: int):
    out.mkdir(parents=True, exist_ok=True)
    print("Cargando catálogo y comparando con Huánuco…", flush=True)
    with db.open('rb') as handle:
        digest = file_digest(handle, 'sha256').hexdigest()
    inventory = load_inventory(db)
    records = sorted(load_cords(db).values(), key=lambda r: (r.quipu_id, r.record_index))
    family_map = families(inventory)
    archaeological = [r for r in records if r.quipu_id != 'QU1001']
    ranked = _rank(archaeological, seed, permutations)
    if len(ranked) < 6:
        raise ValueError("El corpus debe proporcionar al menos seis fichas comparables.")
    reduced = _best_per_family(ranked, family_map)
    base = {r.quipu_id for r, _ in reduced[:5]}
    sensitivity = {}
    for dimension in WEIGHTS:
        weights = {**WEIGHTS, dimension: 0.}
        comparison = _best_per_family(_rank(archaeological, seed, 0, weights), family_map)
        selected = [r.quipu_id for r, _ in comparison[:5]]
        sensitivity[dimension] = {"top5": selected, "jaccard": len(base.intersection(selected)) / len(base.union(selected))}
    p_values = np.array([match.p_value for _, match in ranked])
    harmonic = np.sum(1. / np.arange(1, len(p_values) + 1))
    q_values = dict(zip(((r.quipu_id, r.record_index) for r, _ in ranked),
                        np.minimum(1., harmonic * benjamini_hochberg(p_values))))

    print("Validando bigramas, recurrencia y totales locales…", flush=True)
    pairs = observations(archaeological, inventory, family_map)
    prediction, per_record = prediction_validation(pairs, _seed(seed, 3), seed)
    discovery = discovery_validation(archaeological, inventory, _seed(seed, 4), seed, permutations)
    arithmetic = arithmetic_validation(archaeological, family_map, _seed(seed, 5), seed, permutations)
    print("Generando fichas con coordenadas y demo local…", flush=True)
    totals = block_sums()
    urls = [str(item.get('image_url') or '') for item in inventory.values()]
    links = Counter('principal' if '/images/khipu/' in url else 'miniatura' if '/images/thumbnail/' in url
                    else 'otro' if url else 'sin imagen' for url in urls)
    constants = constant_scan(archaeological, family_map, _seed(seed, 6), permutations)
    results = {"seed": seed, "sqlite_sha256": digest, "permutations": permutations,
               "inventory_count": len(inventory), "record_count": len(archaeological),
               "pieces_with_cords": len({r.quipu_id for r in archaeological}),
               "eligible": len(ranked), "independent_ranked": len(reduced), "image_links": dict(links),
               "reference": {"administrative": ADMINISTRATIVE_REFERENCE, **totals,
                             "reconstruction": totals['state'] + totals['local']},
               "weights": WEIGHTS, "sensitivity": sensitivity, "controls": _control(seed, permutations),
               "prediction": prediction, "discovery": discovery, "arithmetic": arithmetic, "constants": constants,
               "QU0450": _counterexample(pairs)}

    constants_by_key = {(row['quipu_id'], row['record_index']): row for row in constants['supported']}
    by_key = {(record.quipu_id, record.record_index): record for record in archaeological}
    for key, pattern in constants_by_key.items():
        if pattern['q_by'] >= .05:
            continue
        record = by_key[key]
        triplets = [tuple(record.cord(cid) for cid in example['cord_ids']) for example in pattern['examples']]
        pattern['svg'] = f'aritmetica-{key[0]}-{key[1]}.svg'
        svg, boxes = reconstruction(record, None, triplets)
        (out / pattern['svg']).write_text(svg, encoding='utf-8')
        for example in pattern['examples']:
            example['svg_boxes'] = [boxes.get(cid) for cid in example['cord_ids']]
    selected = []
    for place, (record, match) in enumerate(reduced[:6], 1):
        key = (record.quipu_id, record.record_index)
        item = inventory[record.quipu_id]
        site = str(item['provenance'] or 'Sin procedencia')
        context = CONTEXT.get('Inkawasi' if site == 'Incahuasi' else site,
                              'El catálogo de trabajo no documenta el contexto funcional de esta pieza.')
        components = [sum(c.value for c in p) for p in match.parts]
        state = sum(components[i] for i in (0, 1, 4))
        local = sum(components[i] for i in (2, 3, 5))
        sums = [(name, link) for name, opportunities in arithmetic_links(record).items()
                for link in opportunities if sum(c.value for c in link[:-1]) == link[-1].value]
        constant = constants_by_key.get(key)
        triplets = [tuple(record.cord(cid) for cid in example['cord_ids'])
                    for example in constant['examples']] if constant else []
        svg, boxes = reconstruction(record, match, [link for _, link in sums] + triplets)
        name = f'{record.quipu_id}-{record.record_index}'
        (out / f'{name}.svg').write_text(svg, encoding='utf-8')
        stats = {"scope": "mejor alineamiento de la ficha", "p": match.p_value, "q_by": q_values[key],
                 "null_mean": match.null_mean, "null_95": match.null_95, "windows": match.windows,
                 "permutations": permutations}
        detections = [_detection('componente de Huánuco', part, role,
                                  {"sum": total, "share": total / (state + local)}, stats, boxes)
                      for part, role, total in zip(match.parts, ROLES, components)]
        detections.extend(_detection(name, link, 'la cuerda objetivo es igual a la suma de los términos',
                    {"summands": [c.value for c in link[:-1]], "sum": link[-1].value},
                    {"scope": "motivo agregado en familias de validación", **arithmetic['posterior_holdout'],
                     "singleton_null": arithmetic['posterior_singleton_null']}
                    if name == 'total posterior' else {"scope": "exactitud aritmética", "p": None}, boxes)
                  for name, link in sums)
        if constant:
            constant_stats = {"scope": "máximo de las constantes y posiciones de la ficha",
                              **{k: constant[k] for k in ('support', 'triplets', 'p_value', 'q_by', 'null_mean_support')}}
            detections.extend(_detection('resta por constante', group, 'el total menos la constante iguala al resto',
                        {"values": [c.value for c in group], "target_slot": constant['target_slot'],
                         "constant_slot": constant['constant_slot'], "constant": constant['constant']},
                        constant_stats, boxes) for group in triplets)
        row = {"rank": place, "quipu_id": record.quipu_id, "record_index": record.record_index,
               "kh_ids": kh_ids(item), "family": family_map[record.quipu_id], "provenance": site,
               "museum": item['museum'], "context": context, "score": match.score,
               "dimensions": match.dimensions, "components": components,
               "state": state, "local": local, "state_fraction": state / (state + local),
               "quality": {"n_top": len(record.top_level), "completeness": record.top_level_completeness,
                           "n_aligned": sum(map(len, match.parts)),
                           "color_completeness": sum(c.color_is_known for c in record.top_level) / len(record.top_level)},
               "stats": stats, "prediction": per_record.get(key), "constant_pattern": constant,
               "svg": f'{name}.svg',
               "null_histogram": np.histogram(match.null, bins=15, range=(0, 1))[0].tolist()}
        _write_json(out / f'{name}.json', {**row, "detections": detections})
        selected.append(row)
    results['top'] = selected
    _write_json(out / 'experimentos.json', results)
    with (out / 'ranking.csv').open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['puesto_sin_colapsar', 'quipu_id', 'record_index', 'family', 'score', 'p', 'q_by', *WEIGHTS])
        for place, (record, match) in enumerate(ranked, 1):
            key = (record.quipu_id, record.record_index)
            writer.writerow([place, *key, family_map[record.quipu_id], match.score, match.p_value,
                             q_values[key], *match.dimensions.values()])
    (out / 'top5.md').write_text(_report(results), encoding='utf-8')
    (out / 'index.html').write_text(build_demo(results), encoding='utf-8')
    print(out.resolve() / 'index.html', flush=True)


def _report(result):
    lines = ['# Cinco quipus arqueológicos comparados con Huánuco', '',
             f"{result['eligible']} fichas con alineamiento completo de {result['record_count']} fichas con cuerdas. "
             f"{result['independent_ranked']} familias representadas tras agrupar dependencias conocidas. "
             'Los puntajes expresan similitud estructural en el segmento seleccionado.', '',
             '| # | Quipu | Procedencia | Similitud | Bloques | p local | q BY |',
             '| ---: | --- | --- | ---: | --- | ---: | ---: |']
    for row in result['top']:
        kid = ', '.join(row['kh_ids'])
        lines.append(f"| {row['rank']} | {row['quipu_id']} ({kid}) | {row['provenance']} | {row['score']:.4f} | "
                     f"{row['state']} / {row['local']} | {row['stats']['p']:.4f} | {row['stats']['q_by']:.4f} |")
    for row in result['top']:
        lines.extend(['', f"## {row['rank']}. {row['quipu_id']}", '', row['context'], '',
                      f"Componentes en orden de ficha {', '.join(map(str, row['components']))}. "
                      f"Cobertura numérica {row['quality']['completeness']:.1%} en nivel 1. "
                      f"[{row['svg']}]({row['svg']}) · [Evidencia cuerda por cuerda]({row['svg'].replace('.svg', '.json')})."])
    fifth, sixth = result['top'][4:6]
    impact = {dim: WEIGHTS[dim] * (fifth['dimensions'][dim] - sixth['dimensions'][dim]) / sum(WEIGHTS.values())
              for dim in WEIGHTS}
    dimension = max(impact, key=impact.get)
    lines.extend(['', '## Límite del top 5', '',
                  f"{fifth['quipu_id']} supera a {sixth['quipu_id']} por {fifth['score'] - sixth['score']:.4f}. "
                  f"Su mayor ventaja ponderada está en {dimension} ({impact[dimension]:+.4f}). "
                  'El detalle de cada dimensión está en la demo.', '',
                  '[Experimentos reproducibles](experimentos.json) · [Ranking por ficha](ranking.csv).', ''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path('data/quipus.sqlite'))
    parser.add_argument('--out', type=Path, default=Path('results/genome'))
    parser.add_argument('--seed', type=int, default=20261128)
    parser.add_argument('--permutations', type=int, default=4999)
    args = parser.parse_args()
    if args.permutations < 1:
        parser.error('--permutations debe ser positivo')
    run(args.db, args.out, args.seed, args.permutations)


if __name__ == '__main__':
    main()
