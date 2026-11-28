"""Hypothesis M2: do chromatic bigrams carry information about numeric equality?

The question is deliberately narrow and falsifiable:

    For two physically adjacent cords, does knowing the colour *pair*
    ``(c_i, c_{i+1})`` predict ``v_i == v_{i+1}`` better than knowing each
    colour separately, and better than knowing that both cords belong to the
    same group?

Three nested models are compared on the same pairs:

* ``group``    : intercept + same-group indicator
* ``marginal`` : group + one-hot colour of the left cord + one-hot colour of the right
* ``bigram``   : group + one-hot colour pair

The bigram model is the only one that can represent an interaction.  If it does
not beat the marginal model out of sample, the bigram hypothesis is dead and we
say so.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Sequence

import numpy as np

from .model import Record
from .pairs import PairRow, build_pair_table, collection_family
from .stats import fit_logistic, log_loss, sigmoid

OTHER = "__OTHER__"


# ---------------------------------------------------------------------------
# Dataset
# ---------------------------------------------------------------------------


@dataclass
class PairDataset:
    rows: list[PairRow]
    y: np.ndarray
    record_code: np.ndarray
    quipu_code: np.ndarray
    family_code: np.ndarray
    same_group: np.ndarray
    left_color: np.ndarray
    right_color: np.ndarray
    bigram: np.ndarray
    # value-level arrays for the permutation null
    values: np.ndarray
    value_record: np.ndarray
    index_left: np.ndarray
    index_right: np.ndarray
    color_vocab: tuple[str, ...] = ()
    bigram_vocab: tuple[str, ...] = ()

    @property
    def n_pairs(self) -> int:
        return len(self.rows)

    @property
    def n_quipus(self) -> int:
        return len(np.unique(self.quipu_code))

    def permuted_labels(self, rng: np.random.Generator) -> np.ndarray:
        """Recompute equality after shuffling values inside each record.

        This is the correct null for our question: it keeps the value multiset
        of every catalogue record and the physical adjacency of the cords, and
        destroys only the assignment of values to positions and colours.
        """
        keys = rng.random(len(self.values))
        order = np.lexsort((keys, self.value_record))
        shuffled = self.values[order]
        return (shuffled[self.index_left] == shuffled[self.index_right]).astype(float)

    # -- design matrices ---------------------------------------------------
    def design(self, kind: str) -> tuple[np.ndarray, list[str]]:
        n = self.n_pairs
        columns: list[np.ndarray] = [np.ones(n), self.same_group.astype(float)]
        names: list[str] = ["intercept", "same_group"]

        if kind == "group":
            return np.column_stack(columns), names

        if kind == "marginal":
            for offset, array in (("left", self.left_color), ("right", self.right_color)):
                for color in self.color_vocab:
                    columns.append((array == color).astype(float))
                    names.append(f"{offset}_color[{color}]")
            return np.column_stack(columns), names

        if kind == "bigram":
            for pair in self.bigram_vocab:
                columns.append((self.bigram == pair).astype(float))
                names.append(f"bigram[{pair[0]},{pair[1]}]")
            return np.column_stack(columns), names

        raise ValueError(f"unknown design kind: {kind}")


def build_dataset(
    records: Iterable[Record],
    *,
    inventory: dict[str, dict[str, object]] | None = None,
    min_color: int = 100,
    min_bigram: int = 40,
    level: int = 1,
) -> PairDataset:
    records = list(records)
    families_by_quipu = {
        quipu_id: collection_family(str(row.get("alias") or ""))
        for quipu_id, row in (inventory or {}).items()
    }
    rows = build_pair_table(records, level=level)
    if not rows:
        raise ValueError("no evaluable adjacent pairs")

    # -- vocabularies ------------------------------------------------------
    color_counts: dict[str, int] = {}
    bigram_counts: dict[tuple[str, str], int] = {}
    for row in rows:
        color_counts[row.left_color] = color_counts.get(row.left_color, 0) + 1
        color_counts[row.right_color] = color_counts.get(row.right_color, 0) + 1
        key = (row.left_color, row.right_color)
        bigram_counts[key] = bigram_counts.get(key, 0) + 1

    color_vocab = tuple(sorted(c for c, n in color_counts.items() if n >= min_color))
    bigram_vocab = tuple(sorted(p for p, n in bigram_counts.items() if n >= min_bigram))

    # -- categorical arrays ------------------------------------------------
    left_color = np.array(
        [r.left_color if r.left_color in color_vocab else OTHER for r in rows]
    )
    right_color = np.array(
        [r.right_color if r.right_color in color_vocab else OTHER for r in rows]
    )
    bigram = np.array(
        [
            (r.left_color, r.right_color)
            if (r.left_color, r.right_color) in bigram_vocab
            else (OTHER, OTHER)
            for r in rows
        ],
        dtype=object,
    )

    # -- value-level arrays for the permutation ----------------------------
    value_ids: dict[str, int] = {}
    values: list[int] = []
    value_record: list[int] = []
    index_left = np.empty(len(rows), dtype=np.int64)
    index_right = np.empty(len(rows), dtype=np.int64)
    record_code = np.empty(len(rows), dtype=np.int64)
    quipu_ids: dict[str, int] = {}
    quipu_code = np.empty(len(rows), dtype=np.int64)
    families: dict[str, int] = {}
    family_code = np.empty(len(rows), dtype=np.int64)

    # records are enumerated in the same order as build_pair_table
    record_index_by_key = {
        (rec.quipu_id, rec.record_index): i for i, rec in enumerate(records)
    }
    for i, record in enumerate(records):
        for cord in record.level(level):
            if cord.observed:
                value_ids[cord.cord_id] = len(values)
                values.append(int(cord.value))
                value_record.append(i)

    for row_index, row in enumerate(rows):
        index_left[row_index] = value_ids[row.left_id]
        index_right[row_index] = value_ids[row.right_id]
        rec_code = record_index_by_key[(row.quipu_id, row.record_index)]
        record_code[row_index] = rec_code
        quipu_code[row_index] = quipu_ids.setdefault(
            row.quipu_id, len(quipu_ids)
        )
        family = families_by_quipu.get(row.quipu_id, "UNKNOWN")
        family_code[row_index] = families.setdefault(family, len(families))

    return PairDataset(
        rows=rows,
        y=np.array([float(r.values_equal) for r in rows]),
        record_code=record_code,
        quipu_code=quipu_code,
        family_code=family_code,
        same_group=np.array([float(r.same_group) for r in rows]),
        left_color=left_color,
        right_color=right_color,
        bigram=bigram,
        values=np.array(values, dtype=np.int64),
        value_record=np.array(value_record, dtype=np.int64),
        index_left=index_left,
        index_right=index_right,
        color_vocab=color_vocab,
        bigram_vocab=bigram_vocab,
    )


# ---------------------------------------------------------------------------
# Model comparison
# ---------------------------------------------------------------------------


@dataclass
class ModelScore:
    kind: str
    n_features: int
    log_likelihood: float
    log_loss: float
    brier: float


@dataclass
class ModelComparison:
    n_pairs: int
    n_quipus: int
    n_colors: int
    n_bigrams: int
    scores: dict[str, ModelScore]
    lr_bigram_vs_marginal: float
    lr_df: int
    permutation_p: float
    n_permutations: int
    cv: dict[str, float]
    cv_delta: float
    cv_delta_ci: tuple[float, float]
    fold_deltas: list[float] = field(default_factory=list)


def _score(kind: str, fit, X: np.ndarray, y: np.ndarray) -> ModelScore:
    prob = sigmoid(X @ fit.beta)
    return ModelScore(
        kind=kind,
        n_features=X.shape[1],
        log_likelihood=fit.log_likelihood,
        log_loss=log_loss(y, prob),
        brier=float(np.mean((prob - y) ** 2)),
    )


def grouped_folds(clusters: np.ndarray, n_folds: int = 10, seed: int = 0) -> list[np.ndarray]:
    """Deterministic assignment of whole clusters to folds."""
    rng = np.random.default_rng(seed)
    unique = np.unique(clusters)
    shuffled = rng.permutation(unique)
    assignment = {cluster: i % n_folds for i, cluster in enumerate(shuffled)}
    return [np.array([assignment[c] for c in clusters]) == fold for fold in range(n_folds)]


def cross_validate(
    dataset: PairDataset,
    *,
    n_folds: int = 10,
    seed: int = 0,
    l2: float = 1.0,
    cluster: str = "quipu",
) -> dict[str, float]:
    """Leave-cluster-out log-loss for the marginal and bigram models."""
    clusters = dataset.quipu_code if cluster == "quipu" else dataset.family_code
    folds = grouped_folds(clusters, n_folds=n_folds, seed=seed)
    designs = {
        "marginal": dataset.design("marginal")[0],
        "bigram": dataset.design("bigram")[0],
    }
    losses = {kind: np.empty(dataset.n_pairs) for kind in designs}
    for test_mask in folds:
        train_mask = ~test_mask
        for kind, X in designs.items():
            fit = fit_logistic(X[train_mask], dataset.y[train_mask], l2=l2)
            prob = sigmoid(X[test_mask] @ fit.beta)
            losses[kind][test_mask] = -(
                dataset.y[test_mask] * np.log(np.clip(prob, 1e-12, 1 - 1e-12))
                + (1 - dataset.y[test_mask])
                * np.log(np.clip(1 - prob, 1e-12, 1 - 1e-12))
            )
    return {kind: float(loss.mean()) for kind, loss in losses.items()}


def compare_models(
    dataset: PairDataset,
    *,
    n_permutations: int = 10_000,
    seed: int = 20261128,
    l2: float = 1.0,
    n_folds: int = 10,
) -> ModelComparison:
    rng = np.random.default_rng(seed)
    X_marginal, _ = dataset.design("marginal")
    X_bigram, _ = dataset.design("bigram")
    X_group, _ = dataset.design("group")
    y = dataset.y

    fits = {
        "group": fit_logistic(X_group, y, l2=l2),
        "marginal": fit_logistic(X_marginal, y, l2=l2),
        "bigram": fit_logistic(X_bigram, y, l2=l2),
    }
    designs = {"group": X_group, "marginal": X_marginal, "bigram": X_bigram}
    scores = {
        kind: _score(kind, fits[kind], designs[kind], y) for kind in fits
    }

    observed_lr = 2.0 * (
        fits["bigram"].log_likelihood - fits["marginal"].log_likelihood
    )
    lr_df = X_bigram.shape[1] - X_marginal.shape[1]

    null_lr = np.empty(n_permutations)
    for i in range(n_permutations):
        y_perm = dataset.permuted_labels(rng)
        fit_m = fit_logistic(X_marginal, y_perm, l2=l2, n_iter=25)
        fit_b = fit_logistic(X_bigram, y_perm, l2=l2, n_iter=25)
        null_lr[i] = 2.0 * (fit_b.log_likelihood - fit_m.log_likelihood)
    permutation_p = float((np.sum(null_lr >= observed_lr) + 1) / (n_permutations + 1))

    cv = cross_validate(dataset, n_folds=n_folds, seed=seed, l2=l2)
    delta = cv["marginal"] - cv["bigram"]  # positive = bigram is better

    # per-fold deltas give a dependence-aware interval
    clusters = dataset.quipu_code
    folds = grouped_folds(clusters, n_folds=n_folds, seed=seed)
    fold_deltas: list[float] = []
    Xm, Xb = X_marginal, X_bigram
    for test_mask in folds:
        train_mask = ~test_mask
        fm = fit_logistic(Xm[train_mask], y[train_mask], l2=l2)
        fb = fit_logistic(Xb[train_mask], y[train_mask], l2=l2)
        pm = sigmoid(Xm[test_mask] @ fm.beta)
        pb = sigmoid(Xb[test_mask] @ fb.beta)
        fold_deltas.append(
            float(log_loss(y[test_mask], pm) - log_loss(y[test_mask], pb))
        )
    boot = np.random.default_rng(seed + 1)
    draws = [
        float(np.mean(boot.choice(fold_deltas, size=len(fold_deltas), replace=True)))
        for _ in range(2000)
    ]
    ci = (float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975)))

    return ModelComparison(
        n_pairs=dataset.n_pairs,
        n_quipus=dataset.n_quipus,
        n_colors=len(dataset.color_vocab),
        n_bigrams=len(dataset.bigram_vocab),
        scores=scores,
        lr_bigram_vs_marginal=float(observed_lr),
        lr_df=int(lr_df),
        permutation_p=permutation_p,
        n_permutations=n_permutations,
        cv=cv,
        cv_delta=delta,
        cv_delta_ci=ci,
        fold_deltas=fold_deltas,
    )


# ---------------------------------------------------------------------------
# Per-bigram residuals against the marginal model
# ---------------------------------------------------------------------------


@dataclass
class BigramResidual:
    left: str
    right: str
    support: int
    observed_equal: int
    expected_equal: float
    observed_rate: float
    expected_rate: float
    residual: float


def bigram_residuals(
    dataset: PairDataset, *, l2: float = 1.0, minimum_support: int = 40
) -> list[BigramResidual]:
    """Observed minus expected equality counts under the marginal model."""
    X_marginal, _ = dataset.design("marginal")
    fit = fit_logistic(X_marginal, dataset.y, l2=l2)
    expected = sigmoid(X_marginal @ fit.beta)

    buckets: dict[tuple[str, str], list[int]] = {}
    for i, pair in enumerate(dataset.bigram):
        buckets.setdefault(tuple(pair), []).append(i)

    out: list[BigramResidual] = []
    for pair, indices in buckets.items():
        if len(indices) < minimum_support:
            continue
        idx = np.array(indices)
        observed = float(dataset.y[idx].sum())
        exp = float(expected[idx].sum())
        variance = float((expected[idx] * (1 - expected[idx])).sum())
        out.append(
            BigramResidual(
                left=pair[0],
                right=pair[1],
                support=len(idx),
                observed_equal=int(observed),
                expected_equal=exp,
                observed_rate=observed / len(idx),
                expected_rate=exp / len(idx),
                residual=(observed - exp) / np.sqrt(max(variance, 1e-9)),
            )
        )
    out.sort(key=lambda r: r.residual, reverse=True)
    return out
