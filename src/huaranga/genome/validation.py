"""Held-out prediction and conditional controls for colour and repeated values."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256

import numpy as np
from scipy import sparse
from scipy.optimize import minimize
from scipy.special import expit

from .alignment import groups
from .families import families
from .model import Cord, Record
from .stats import benjamini_hochberg, empirical_p


@dataclass(frozen=True)
class Observation:
    a: Cord
    b: Cord
    family: str
    provenance: str
    features: tuple[float, ...]

    @property
    def label(self) -> int:
        return int(self.a.value == self.b.value)


def observations(records, inventory, family_map) -> list[Observation]:
    out = []
    for record in records:
        parts = groups(record)
        seq = record.top_level
        by_id = {cord.cord_id: (i, j, len(part)) for i, part in enumerate(parts)
                 for j, cord in enumerate(part)}
        colors = Counter(c.primary_color for c in seq if c.color_is_known)
        n_known = sum(colors.values())
        provenance = str(inventory[record.quipu_id].get("provenance") or "Sin procedencia")
        for i, (a, b) in enumerate(zip(seq, seq[1:])):
            if not (a.observed and b.observed and a.color_is_known and b.color_is_known):
                continue
            ga, ja, na = by_id[a.cord_id]
            gb, jb, nb = by_id[b.cord_id]
            features = (float(ga == gb), np.log1p(na), np.log1p(nb),
                        ja / max(1, na - 1), jb / max(1, nb - 1),
                        i / max(1, len(seq) - 1), np.log1p(len(seq)),
                        colors[a.primary_color] / n_known, colors[b.primary_color] / n_known)
            out.append(Observation(a, b, family_map[record.quipu_id], provenance, features))
    return out


def _categories(obs: Observation) -> tuple[str, ...]:
    x, y = obs.a.primary_color, obs.b.primary_color
    return (f"site={obs.provenance}", f"left={x}", f"right={y}", f"pair={x}|{y}")


def _matrix(rows, vocabulary, kind: int):
    # 0: structure and provenance. 1: add separate colors. 2: add
    # interactions. 3: marginal colors alone, without structural information.
    include = (slice(1), slice(3), slice(4), slice(1, 3))[kind]
    cats = [(i, vocabulary[cat]) for i, row in enumerate(rows)
            for cat in _categories(row)[include] if cat in vocabulary]
    ri, ci = zip(*cats) if cats else ([], [])
    categorical = sparse.csr_matrix((np.ones(len(ri)), (ri, ci)), shape=(len(rows), len(vocabulary)))
    n_features = (7, 9, 9, 0)[kind]
    features = sparse.csr_matrix([(1., *row.features[:n_features],
                                   *([row.a.primary_color == row.b.primary_color] if kind == 2 else []))
                                  for row in rows])
    return sparse.hstack((features, categorical), format="csr")


def _fit_predict(train, test):
    counts = Counter(cat for row in train for cat in _categories(row))
    vocabulary = {cat: i for i, cat in enumerate(sorted(cat for cat, n in counts.items() if n >= 30))}
    y = np.array([row.label for row in train])
    truth = np.array([row.label for row in test])
    predictions = []
    for model in range(4):
        x = _matrix(train, vocabulary, model)
        xt = _matrix(test, vocabulary, model)

        def objective(beta):
            eta = x @ beta
            penalty = 2 * beta.copy()
            penalty[0] = 0
            loss = np.logaddexp(0, eta).sum() - y @ eta + .5 * penalty @ beta
            return loss, x.T @ (expit(eta) - y) + penalty

        fit = minimize(objective, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                       options={"maxiter": 500, "ftol": 1e-10})
        if not fit.success:
            raise RuntimeError(fit.message)
        eta = xt @ fit.x
        predictions.append(np.logaddexp(0, eta) - truth * eta)
    return np.stack(predictions, axis=1)


def _cluster_summary(loss: np.ndarray, labels: list[str], rng) -> dict:
    distinct, inverse = np.unique(labels, return_inverse=True)
    per_family = np.stack([loss[inverse == i].mean(axis=0) for i in range(len(distinct))])
    delta = per_family[:, 1] - per_family[:, 2]
    ci = None
    if len(delta) >= 2:
        bootstrap = rng.choice(delta, size=(3000, len(delta)), replace=True).mean(axis=1)
        ci = np.quantile(bootstrap, [.025, .975]).tolist()
    return {"families": len(distinct), "pairs": len(loss),
            "loss_pair_mean": loss.mean(axis=0).tolist(),
            "loss_family_mean": per_family.mean(axis=0).tolist(),
            "bigram_gain_family_ci95": ci}


def prediction_validation(rows: list[Observation], rng, seed: int) -> tuple[dict, dict]:
    labels = [row.family for row in rows]
    names = sorted(set(labels))
    folds = dict(zip(rng.permutation(names), np.arange(len(names)) % 5))
    loss = np.empty((len(rows), 4))
    for fold in range(5):
        train, test, indices = [], [], []
        for i, row in enumerate(rows):
            if folds[row.family] == fold:
                test.append(row)
                indices.append(i)
            else:
                train.append(row)
        loss[indices] = _fit_predict(train, test)
    overall = _cluster_summary(loss, labels, rng)
    overall["equal"] = sum(row.label for row in rows)
    overall["model_order"] = ["estructura y procedencia", "con color marginal", "con bigrama", "solo color marginal"]
    overall["seed"] = seed
    sites = Counter(row.provenance for row in rows if row.provenance != "Sin procedencia")
    overall["held_out_provenance"] = {}
    for site, _ in sites.most_common(3):
        test = [row for row in rows if row.provenance == site]
        blocked = {row.family for row in test}
        train = [row for row in rows if row.family not in blocked]
        overall["held_out_provenance"][site] = _cluster_summary(
            _fit_predict(train, test), [r.family for r in test], rng)

    per_record = defaultdict(list)
    for row, losses in zip(rows, loss):
        per_record[(row.a.quipu_id, row.a.record_index)].append(losses)
    return overall, {key: {"pairs": len(value), "loss": np.mean(value, axis=0).tolist()}
                     for key, value in per_record.items()}


def _expected(a, b, strata, counts, sizes):
    x, y = strata[a], strata[b]
    numerator = sum(n * counts[y][v] for v, n in counts[x].items())
    denominator = sizes[x] * sizes[y]
    if x == y:
        numerator -= sizes[x]
        denominator -= sizes[x]
    return numerator / denominator


def _family_split(family: str, seed: int) -> int:
    return sha256(f"{seed}:{family}".encode()).digest()[0] % 2


def _repeat_scan(records, family_map, *, condition_on_color: bool, seed: int):
    """Residuals against exact equality probability for a fixed group histogram."""
    data = defaultdict(lambda: defaultdict(lambda: np.zeros(3)))
    windows = defaultdict(list)
    for record in records:
        family = family_map[record.quipu_id]
        for group in groups(record):
            values = {i: cord.value for i, cord in enumerate(group) if cord.observed and cord.color_is_known}
            if len(values) < 2:
                continue
            strata = {i: group[i].primary_color if condition_on_color else "*" for i in values}
            counts = defaultdict(Counter)
            for i, v in values.items():
                counts[strata[i]][v] += 1
            sizes = Counter(strata.values())
            for a, b in ((i, j) for i in values for j in range(i + 1, i + 6) if j in values):
                lag = b - a
                expected = _expected(a, b, strata, counts, sizes)
                delta = int(values[a] == values[b])
                if condition_on_color and lag == 1:
                    motif = (strata[a], strata[b])
                elif not condition_on_color:
                    motif = lag
                else:
                    continue
                data[motif][family] += [delta, expected, 1]
                if not condition_on_color and 0 < expected < 1 and _family_split(family, seed) == 1:
                    windows[motif].append((family, values, a, b, strata, expected))
    return data, windows


def _motif_summary(data, rng):
    totals = np.array(list(data.values()))
    observed, expected, n = totals.sum(axis=0)
    residual = (totals[:, 0] - totals[:, 1]) / totals[:, 2]
    bootstrap = rng.choice(residual, size=(3000, len(residual)), replace=True).mean(axis=1)
    return {"pairs": int(n), "families": len(totals), "observed_equal": int(observed),
            "expected_equal": float(expected), "gain_family_mean": float(residual.mean()),
            "gain_family_ci95": np.quantile(bootstrap, [.025, .975]).tolist()}


def discovery_validation(records: list[Record], inventory, rng, seed: int, permutations: int) -> dict:
    family_map = families(inventory)
    chromatic, _ = _repeat_scan(records, family_map, condition_on_color=True, seed=seed)
    serial, windows = _repeat_scan(records, family_map, condition_on_color=False, seed=seed)
    split = lambda data, part: {f: row for f, row in data.items() if _family_split(f, seed) == part}
    # Ordered bigrams selected in one partition, estimates reported in the other.
    candidates = []
    for motif, counts in sorted(chromatic.items()):
        train = split(counts, 0)
        if len(train) >= 8 and sum(row[2] for row in train.values()) >= 60:
            results = _motif_summary(train, rng)
            candidates.append((results["gain_family_mean"], motif))
    leading = max(candidates)[1] if candidates else None
    bigrams = []
    if leading is not None:
        train, test = (split(chromatic[leading], part) for part in (0, 1))
        bigrams.append({"colors": leading, "discovery": _motif_summary(train, rng),
                        "holdout": _motif_summary(test, rng) if test else None})

    # New hypothesis search: lag 2–5, to complement the adjacent-pair hypothesis.
    search = {_lag: _motif_summary(split(serial[_lag], 0), rng) for _lag in range(2, 6)}
    lag = max(search, key=lambda k: search[k]["gain_family_mean"])
    holdout = _motif_summary(split(serial[lag], 1), rng)
    holdout_families = split(serial[lag], 1)
    by_group = defaultdict(list)
    for family, values, a, b, _, expected in windows[lag]:
        by_group[id(values)].append((family, values, a, b, expected))
    null = np.zeros(permutations)
    observed = 0.
    for group in by_group.values():
        family, values, _, _, _ = group[0]
        indices = {i: j for j, i in enumerate(values)}
        v = np.array(list(values.values()))
        simulated = rng.permuted(np.broadcast_to(v, (permutations, len(v))), axis=1)
        a = [indices[item[2]] for item in group]
        b = [indices[item[3]] for item in group]
        expected = sum(item[4] for item in group)
        weight = 1 / holdout_families[family][2] / holdout["families"]
        null += weight * ((simulated[:, a] == simulated[:, b]).sum(axis=1) - expected)
        observed += weight * ((v[a] == v[b]).sum() - expected)
    holdout.update(p_value=empirical_p(observed, null), permutations=permutations)
    return {"bigram_interaction_candidates": len(candidates), "bigram_conditional": bigrams,
            "lag_search": search, "selected_lag": lag, "lag_holdout": holdout}


def arithmetic_links(record: Record) -> dict[str, list[tuple[Cord, ...]]]:
    """Predefined short-range subtotal opportunities, with the target last."""
    parts = groups(record)
    links = {name: [] for name in ("total posterior", "total anterior", "madre e hijas")}
    for i, group in enumerate(parts):
        if len(group) < 2 or not all(c.observed for c in group):
            continue
        if i and len(parts[i - 1]) == 1 and parts[i - 1][0].group_id and parts[i - 1][0].observed:
            links["total anterior"].append((*group, *parts[i - 1]))
        if i + 1 < len(parts) and len(parts[i + 1]) == 1 and parts[i + 1][0].group_id and parts[i + 1][0].observed:
            links["total posterior"].append((*group, *parts[i + 1]))
    for cord in record.cords:
        kids = record.children_of(cord.cord_id)
        if cord.observed and len(kids) >= 2 and all(c.observed for c in kids):
            links["madre e hijas"].append((*kids, cord))
    return links


def arithmetic_validation(records, family_map, rng, seed: int, permutations: int) -> dict:
    results = [{}, {}]
    stricter = {}
    held_out_examples = []
    for record in records:
        motifs = arithmetic_links(record)
        if not any(motifs.values()):
            continue
        family = family_map[record.quipu_id]
        part = _family_split(family, seed)
        relevant = {c.cord_id: c for links in motifs.values() for link in links for c in link}
        shuffled = {}
        for level in {c.level for c in relevant.values()}:
            pool = [c for c in record.level(level) if c.observed]
            v = np.array([c.value for c in pool])
            draws = rng.permuted(np.broadcast_to(v, (permutations, len(v))), axis=1)
            for i, cord in enumerate(pool):
                if cord.cord_id in relevant:
                    shuffled[cord.cord_id] = draws[:, i]
        for motif, links in motifs.items():
            if not links:
                continue
            simulated = np.zeros(permutations)
            observed = 0
            for link in links:
                observed += sum(c.value for c in link[:-1]) == link[-1].value
                terms = np.stack([shuffled[c.cord_id] for c in link])
                simulated += terms[:-1].sum(axis=0) == terms[-1]
            per_family = results[part].setdefault(motif, {})
            prev_obs, prev_null, prev_n = per_family.get(family, (0, 0., 0))
            per_family[family] = (prev_obs + observed, prev_null + simulated, prev_n + len(links))
        if part == 1 and motifs["total posterior"]:
            singletons = [p[0] for p in groups(record) if len(p) == 1 and p[0].group_id and p[0].observed]
            values = np.array([c.value for c in singletons])
            indices = {c.cord_id: i for i, c in enumerate(singletons)}
            draws = rng.permuted(np.broadcast_to(values, (permutations, len(values))), axis=1)
            null = np.zeros(permutations)
            observed = 0
            for link in motifs["total posterior"]:
                target = link[-1]
                total = sum(c.value for c in link[:-1])
                null += draws[:, indices[target.cord_id]] == total
                if target.value == total:
                    observed += 1
                    held_out_examples.append({"quipu_id": record.quipu_id,
                                              "record_index": record.record_index,
                                              "cord_ids": [c.cord_id for c in link],
                                              "positions": [c.recorded_order for c in link],
                                              "values": [c.value for c in link],
                                              "family": family})
            prev_obs, prev_null, prev_n = stricter.get(family, (0, 0., 0))
            stricter[family] = (prev_obs + observed, prev_null + null, prev_n + len(motifs["total posterior"]))

    summary = []
    for partition in results:
        reported = {}
        for motif, data in sorted(partition.items()):
            descriptive = {key: (obs, null.mean(), n) for key, (obs, null, n) in data.items()}
            stats = _motif_summary(descriptive, rng)
            null = np.mean([draws / n for _, draws, n in data.values()], axis=0)
            observed = np.mean([obs / n for obs, _, n in data.values()])
            stats.update(p_value=empirical_p(observed, null), permutations=permutations)
            reported[motif] = stats
        summary.append(reported)
    best = max(summary[0], key=lambda key: summary[0][key]["gain_family_mean"])
    observed = np.mean([obs / n for obs, _, n in stricter.values()])
    null = np.mean([draws / n for _, draws, n in stricter.values()], axis=0)
    return {"discovery": summary[0], "selected": best, "holdout": summary[1][best],
            "posterior_holdout": summary[1]["total posterior"],
            "posterior_examples": held_out_examples,
            "posterior_singleton_null": {"p_value": empirical_p(observed, null),
                                         "expected_equal": sum(draws.mean() for _, draws, _ in stricter.values()),
                                         "permutations": permutations}}


def _constant_statistics(values):
    """Maximum support for a fixed subtrahend, in either role of either operand."""
    best = np.zeros(len(values), dtype=int)
    for target in range(3):
        a, b = [i for i in range(3) if i != target]
        equality = values[..., target] == values[..., a] + values[..., b]
        for constant, remaining in ((a, b), (b, a)):
            fixed = values[..., constant]
            valid = equality & (fixed > 0) & (values[..., remaining] > 0)
            # Count support at each constant without allocating an n×n matrix.
            coded = np.where(valid, fixed, -1)
            coded.sort(axis=1)
            counts = np.zeros(len(values), dtype=int)
            previous = np.full(len(values), -1)
            for column in coded.T:
                counts = np.where(column <= 0, 0, np.where(column == previous, counts + 1, 1))
                best = np.maximum(best, counts)
                previous = column
    return best


def constant_scan(records, family_map, rng, permutations: int) -> dict:
    """Replicate the documented Inkawasi rule and screen the corpus beyond it."""
    results = []
    for record in records:
        triplets = [group for group in groups(record) if len(group) == 3
                    and all(c.observed and c.value > 0 for c in group)]
        if len(triplets) < 3:
            continue
        values = np.array([[c.value for c in group] for group in triplets])
        distinct = [(target, fixed, other) for target in range(3) for fixed in range(3)
                    if target != fixed for other in range(3) if other not in (target, fixed)]
        patterns = defaultdict(list)
        for i, row in enumerate(values):
            for target, fixed, other in distinct:
                if row[target] == row[fixed] + row[other]:
                    patterns[target, fixed, row[fixed]].append(i)
        support = max(map(len, patterns.values()), default=0)
        if support < 2:
            results.append({"quipu_id": record.quipu_id, "record_index": record.record_index,
                            "triplets": len(triplets), "support": support, "p_value": 1.})
            continue
        key = max(patterns, key=lambda key: (len(patterns[key]), -key[0], -key[1], -key[2]))
        target, fixed, constant = key
        matching = patterns[key]
        # Under this null, each of the three ordinal positions keeps exactly
        # its observed distribution, including every occurrence of a constant.
        simulated = rng.permuted(np.broadcast_to(values, (permutations, *values.shape)), axis=1)
        null = _constant_statistics(simulated)
        # Circular offsets preserve within-column serial order, including runs
        # of repeated values. A common shift of all columns changes no statistic.
        n = len(values)
        offsets = np.arange(n)
        first = np.broadcast_to(values[:, 0], (n, n, n))
        rotations = (offsets[:, None] + offsets[None, :]) % n
        second = np.broadcast_to(values[rotations, 1][:, None, :], first.shape)
        third = np.broadcast_to(values[rotations, 2][None, :, :], first.shape)
        # Bound working memory for long pieces by processing one offset at a time.
        circular = np.concatenate([_constant_statistics(np.stack((a, b, c), axis=2))
                                   for a, b, c in zip(first, second, third)])
        results.append({"quipu_id": record.quipu_id, "record_index": record.record_index,
                        "family": family_map[record.quipu_id], "triplets": len(triplets), "support": support,
                        "target_slot": target + 1, "constant_slot": fixed + 1, "constant": int(constant),
                        "constant_slot_occurrences": int((values[:, fixed] == constant).sum()),
                        "p_value": empirical_p(support, null), "null_mean_support": float(null.mean()),
                        "p_circular": float((circular >= support).mean()), "circular_arrangements": len(circular),
                        "examples": [{"values": [c.value for c in triplets[i]],
                                      "cord_ids": [c.cord_id for c in triplets[i]],
                                      "positions": [c.recorded_order for c in triplets[i]],
                                      "colors": [c.color_pattern for c in triplets[i]]} for i in matching],
                        "counterexamples": [{"values": values[i].tolist(),
                                              "positions": [c.recorded_order for c in triplets[i]],
                                              "cord_ids": [c.cord_id for c in triplets[i]]}
                                             for i in np.flatnonzero(values[:, fixed] == constant) if i not in matching]})
    harmonic = np.sum(1 / np.arange(1, len(results) + 1))
    adjusted = np.minimum(1., harmonic * benjamini_hochberg(np.array([r['p_value'] for r in results])))
    adjusted_circular = np.minimum(1., harmonic * benjamini_hochberg(
        np.array([r.get('p_circular', 1.) for r in results])))
    for row, q, q_circ in zip(results, adjusted, adjusted_circular):
        row['q_by'] = float(q)
        row['q_circular_by'] = float(q_circ)
    return {"tested_records": len(results), "permutations": permutations,
            "supported": sorted((r for r in results if r['support'] >= 2),
                                key=lambda r: (r['p_value'], -r['support'], r['quipu_id']))}
