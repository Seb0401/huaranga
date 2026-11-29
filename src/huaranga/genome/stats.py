"""Small, dependency-light statistical primitives.

Everything here is deterministic given a seed and is unit-tested, because the
whole claim of the project rests on these numbers being reproducible.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


# ---------------------------------------------------------------------------
# Logistic regression (ridge-penalised IRLS)
# ---------------------------------------------------------------------------


def sigmoid(eta: np.ndarray) -> np.ndarray:
    out = np.empty_like(eta, dtype=float)
    positive = eta >= 0
    out[positive] = 1.0 / (1.0 + np.exp(-eta[positive]))
    exp_eta = np.exp(eta[~positive])
    out[~positive] = exp_eta / (1.0 + exp_eta)
    return out


@dataclass(frozen=True)
class LogisticFit:
    beta: np.ndarray
    n_iter: int
    converged: bool
    log_likelihood: float

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return sigmoid(X @ self.beta)


def fit_logistic(
    X: np.ndarray,
    y: np.ndarray,
    *,
    l2: float = 1.0,
    n_iter: int = 50,
    tol: float = 1e-8,
) -> LogisticFit:
    """Ridge-penalised logistic regression fitted by Newton/IRLS.

    The intercept (column 0) is never penalised.  A small ridge keeps the fit
    finite when a colour bigram perfectly separates equal from unequal pairs,
    which happens with rare colours.
    """
    n, p = X.shape
    beta = np.zeros(p)
    penalty = np.full(p, l2)
    penalty[0] = 0.0
    identity = np.eye(p)

    ll = -np.inf
    converged = False
    iterations = 0
    for iterations in range(1, n_iter + 1):
        eta = X @ beta
        prob = sigmoid(eta)
        weight = np.maximum(prob * (1.0 - prob), 1e-9)
        gradient = X.T @ (y - prob) - penalty * beta
        hessian = X.T @ (X * weight[:, None]) + penalty[:, None] * identity
        try:
            step = np.linalg.solve(hessian, gradient)
        except np.linalg.LinAlgError:  # pragma: no cover - defensive
            step = np.linalg.lstsq(hessian, gradient, rcond=None)[0]
        beta = beta + step
        new_ll = log_likelihood(X, y, beta)
        if abs(new_ll - ll) < tol * max(1.0, abs(ll)):
            ll = new_ll
            converged = True
            break
        ll = new_ll

    return LogisticFit(beta=beta, n_iter=iterations, converged=converged, log_likelihood=ll)


def log_likelihood(X: np.ndarray, y: np.ndarray, beta: np.ndarray) -> float:
    eta = X @ beta
    # stable log-likelihood
    return float(np.sum(y * eta - np.logaddexp(0.0, eta)))


def log_loss(y: np.ndarray, prob: np.ndarray, eps: float = 1e-12) -> float:
    prob = np.clip(prob, eps, 1.0 - eps)
    return float(-np.mean(y * np.log(prob) + (1.0 - y) * np.log(1.0 - prob)))


# ---------------------------------------------------------------------------
# Resampling
# ---------------------------------------------------------------------------


def permutation_within_groups(
    values: np.ndarray,
    groups: np.ndarray,
    rng: np.random.Generator,
) -> np.ndarray:
    """Shuffle ``values`` inside each group, preserving group sizes.

    This is the null that keeps the value multiset of every catalogue record
    intact while destroying any association between a cord's value and its
    colour, position or group label.
    """
    out = values.copy()
    order = np.argsort(groups, kind="stable")
    sorted_groups = groups[order]
    boundaries = np.flatnonzero(np.diff(sorted_groups)) + 1
    starts = np.concatenate(([0], boundaries))
    ends = np.concatenate((boundaries, [len(sorted_groups)]))
    for start, end in zip(starts, ends):
        block = order[start:end]
        out[block] = rng.permutation(values[block])
    return out


def cluster_bootstrap_indices(
    clusters: np.ndarray, rng: np.random.Generator
) -> np.ndarray:
    """Resample whole clusters (used to respect dependence between quipus)."""
    unique = np.unique(clusters)
    drawn = rng.choice(unique, size=len(unique), replace=True)
    lookup = {cluster: np.flatnonzero(clusters == cluster) for cluster in unique}
    return np.concatenate([lookup[cluster] for cluster in drawn])


def benjamini_hochberg(pvalues: np.ndarray) -> np.ndarray:
    """Benjamini-Hochberg adjusted p-values (q-values)."""
    pvalues = np.asarray(pvalues, dtype=float)
    n = len(pvalues)
    if n == 0:
        return pvalues
    order = np.argsort(pvalues)
    ranked = pvalues[order]
    adjusted = ranked * n / np.arange(1, n + 1)
    adjusted = np.minimum.accumulate(adjusted[::-1])[::-1]
    adjusted = np.clip(adjusted, 0.0, 1.0)
    out = np.empty(n)
    out[order] = adjusted
    return out


def empirical_p(observed: float, null: np.ndarray, alternative: str = "greater") -> float:
    """Add-one empirical p-value so that p is never exactly zero."""
    null = np.asarray(null, dtype=float)
    if alternative == "greater":
        count = np.sum(null >= observed)
    elif alternative == "less":
        count = np.sum(null <= observed)
    else:
        count = np.sum(np.abs(null) >= abs(observed))
    return float((count + 1) / (len(null) + 1))


def bootstrap_ci(
    values: np.ndarray,
    *,
    n_boot: int = 2000,
    seed: int = 0,
    alpha: float = 0.05,
) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    values = np.asarray(values, dtype=float)
    draws = rng.choice(values, size=(n_boot, len(values)), replace=True).mean(axis=1)
    return (
        float(np.quantile(draws, alpha / 2)),
        float(np.quantile(draws, 1 - alpha / 2)),
    )
