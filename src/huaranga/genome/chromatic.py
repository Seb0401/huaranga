"""Hypothesis H1: does colour mark numeric units?

The test is deliberately length-free so that it cannot be confounded by the
length distribution of colour runs.  We look only at *adjacent pairs* of
top-level cords and ask:

    P(v_i == v_{i+1} | c_i == c_{i+1})  >  P(v_i == v_{i+1} | c_i != c_{i+1}) ?

The null shuffles colour labels inside each catalogue record.  That keeps the
value multiset, the physical positions, the adjacency graph and the group
structure fixed, and destroys only the assignment of colours to cords.  If the
observed contrast survives, colour is selecting which pairs are numerically
equal.

Controls that are reported alongside:

* cluster bootstrap by quipu and by collection family (UR1033, AS033 ...);
* per-quipu effect sizes, so a single piece cannot carry the result;
* leave-one-provenance-out;
* leave-one-collection-out.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .runs import RunTable


@dataclass
class PairIndex:
    """Adjacent, measured, colour-known pairs of one record sequence."""

    left: np.ndarray
    right: np.ndarray
    record: np.ndarray
    quipu: np.ndarray
    family: np.ndarray
    provenance: np.ndarray
    equal: np.ndarray  # value equality, fixed under colour permutations


def build_pair_index(
    table: RunTable,
    *,
    quipu_of_record: list[str],
    family_of_quipu: dict[str, str],
    provenance_of_quipu: dict[str, str],
) -> PairIndex:
    n = table.n_cords
    if n < 2:
        raise ValueError("empty run table")
    left = np.arange(n - 1)
    right = left + 1
    keep = (
        (table.record[left] == table.record[right])
        & table.observed[left]
        & table.observed[right]
        & (table.color[left] >= 0)
        & (table.color[right] >= 0)
    )
    left, right = left[keep], right[keep]
    record = table.record[left]
    quipu = np.array([quipu_of_record[r] for r in record], dtype=object)
    family = np.array([family_of_quipu.get(q, "UNKNOWN") for q in quipu], dtype=object)
    provenance = np.array(
        [provenance_of_quipu.get(q) or "UNKNOWN" for q in quipu], dtype=object
    )
    return PairIndex(
        left=left,
        right=right,
        record=record,
        quipu=quipu,
        family=family,
        provenance=provenance,
        equal=(table.value[left] == table.value[right]),
    )


def _contrast(equal: np.ndarray, same: np.ndarray) -> tuple[float, float, float, int, int]:
    same_n = int(same.sum())
    diff_n = int((~same).sum())
    if same_n == 0 or diff_n == 0:
        return float("nan"), float("nan"), float("nan"), same_n, diff_n
    rate_same = float(equal[same].mean())
    rate_diff = float(equal[~same].mean())
    return rate_same, rate_diff, rate_same - rate_diff, same_n, diff_n


@dataclass
class ChromaticAssociation:
    n_pairs: int
    n_quipus: int
    n_families: int
    same_n: int
    diff_n: int
    rate_same: float
    rate_diff: float
    ratio: float
    difference: float
    null_difference_mean: float
    null_difference_sd: float
    z: float
    p_value: float
    n_permutations: int
    ci_low: float
    ci_high: float
    family_ci_low: float
    family_ci_high: float
    per_quipu: dict[str, float] = field(default_factory=dict)
    leave_one_out: dict[str, float] = field(default_factory=dict)
    leave_one_provenance_out: dict[str, float] = field(default_factory=dict)
    leave_one_family_out: dict[str, float] = field(default_factory=dict)

    @property
    def quipus_positive(self) -> int:
        return sum(1 for value in self.per_quipu.values() if value > 0)


def _bootstrap_ci(
    equal: np.ndarray,
    same: np.ndarray,
    clusters: np.ndarray,
    *,
    rng: np.random.Generator,
    n_boot: int = 2000,
) -> tuple[float, float]:
    unique = np.unique(clusters)
    members = {cluster: np.flatnonzero(clusters == cluster) for cluster in unique}
    draws = np.empty(n_boot)
    for i in range(n_boot):
        chosen = rng.choice(unique, size=len(unique), replace=True)
        idx = np.concatenate([members[cluster] for cluster in chosen])
        rate_same, rate_diff, _, _, _ = _contrast(equal[idx], same[idx])
        draws[i] = rate_same - rate_diff
    draws = draws[np.isfinite(draws)]
    return float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975))


def chromatic_association_test(
    table: RunTable,
    pairs: PairIndex,
    *,
    n_permutations: int = 10_000,
    seed: int = 20261128,
    n_bootstrap: int = 2_000,
) -> ChromaticAssociation:
    rng = np.random.default_rng(seed)
    equal = pairs.equal

    same = table.color[pairs.left] == table.color[pairs.right]
    rate_same, rate_diff, difference, same_n, diff_n = _contrast(equal, same)
    ratio = rate_same / rate_diff if rate_diff else float("nan")

    null = np.empty(n_permutations)
    for i in range(n_permutations):
        color = table.permute_colors(rng)
        same_perm = color[pairs.left] == color[pairs.right]
        _, _, diff_perm, _, _ = _contrast(equal, same_perm)
        null[i] = diff_perm
    null = null[np.isfinite(null)]
    z = (difference - null.mean()) / max(null.std(), 1e-12)
    p_value = float((np.sum(null >= difference) + 1) / (len(null) + 1))

    ci_low, ci_high = _bootstrap_ci(
        equal, same, pairs.quipu, rng=np.random.default_rng(seed + 1), n_boot=n_bootstrap
    )
    family_low, family_high = _bootstrap_ci(
        equal, same, pairs.family, rng=np.random.default_rng(seed + 2), n_boot=n_bootstrap
    )

    per_quipu: dict[str, float] = {}
    for quipu in np.unique(pairs.quipu):
        mask = pairs.quipu == quipu
        _, _, diff_q, same_q, diff_qn = _contrast(equal[mask], same[mask])
        if same_q >= 5 and diff_qn >= 5:
            per_quipu[str(quipu)] = float(diff_q)

    leave_one_out: dict[str, float] = {}
    for quipu in np.unique(pairs.quipu):
        mask = pairs.quipu != quipu
        _, _, diff_q, _, _ = _contrast(equal[mask], same[mask])
        leave_one_out[str(quipu)] = float(diff_q)

    leave_one_provenance_out: dict[str, float] = {}
    for provenance in np.unique(pairs.provenance):
        mask = pairs.provenance != provenance
        _, _, diff_p, _, _ = _contrast(equal[mask], same[mask])
        leave_one_provenance_out[str(provenance)] = float(diff_p)

    leave_one_family_out: dict[str, float] = {}
    for family in np.unique(pairs.family):
        mask = pairs.family != family
        _, _, diff_f, _, _ = _contrast(equal[mask], same[mask])
        leave_one_family_out[str(family)] = float(diff_f)

    return ChromaticAssociation(
        n_pairs=len(equal),
        n_quipus=len(np.unique(pairs.quipu)),
        n_families=len(np.unique(pairs.family)),
        same_n=same_n,
        diff_n=diff_n,
        rate_same=rate_same,
        rate_diff=rate_diff,
        ratio=ratio,
        difference=difference,
        null_difference_mean=float(null.mean()),
        null_difference_sd=float(null.std()),
        z=float(z),
        p_value=p_value,
        n_permutations=len(null),
        ci_low=ci_low,
        ci_high=ci_high,
        family_ci_low=family_low,
        family_ci_high=family_high,
        per_quipu=per_quipu,
        leave_one_out=leave_one_out,
        leave_one_provenance_out=leave_one_provenance_out,
        leave_one_family_out=leave_one_family_out,
    )
