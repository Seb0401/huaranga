"""Compare six ordered components with the published Huánuco reconstruction."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby

import numpy as np

from .model import Cord, Record
from .model_reference import reference_record
from .stats import empirical_p

ROLES = ("Estatal 1", "Estatal 2", "Local 1", "Local 2", "Estatal 3", "Local 3")
WEIGHTS = {"proporciones": .45, "perfil_ordinal": .20, "grupos": .15,
           "repetición": .12, "color": .08}
REFERENCE_WINDOWS = ((0, 1, 2, 3, 5, 6),)


def groups(record: Record) -> tuple[tuple[Cord, ...], ...]:
    # A repeated identifier after a gap never joins two noncontiguous runs.
    return tuple(tuple(run) for _, run in groupby(
        record.top_level, key=lambda cord: cord.group_id if cord.group_id else cord.cord_id
    ))


def _lag_rates(values: np.ndarray) -> np.ndarray:
    return np.stack([
        (values[:, lag:] == values[:, :-lag]).mean(axis=1)
        if values.shape[1] > lag else np.zeros(len(values))
        for lag in (1, 2)
    ], axis=1)


def _profiles(values: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    sums = values.sum(axis=1)
    # Cumulative value at four fractional positions with linear interpolation.
    positions = np.arange(1, 5) * values.shape[1] / 5
    stops = positions.astype(int)
    cumulative = np.pad(values.cumsum(axis=1), ((0, 0), (1, 0)))
    profile = cumulative[:, stops] + (positions - stops) * values[:, stops]
    return sums, profile / np.maximum(sums[:, None], 1), _lag_rates(values)


_MODEL = groups(reference_record())
_MODEL_PARTS = tuple(_MODEL[i] for i in REFERENCE_WINDOWS[0])
_MODEL_SUMS, _MODEL_PROFILES, _MODEL_REPETITION = (
    np.concatenate(metric, axis=0) for metric in zip(*[
        _profiles(np.array([[cord.value for cord in part]])) for part in _MODEL_PARTS
    ])
)
_MODEL_FRACTIONS = _MODEL_SUMS / _MODEL_SUMS.sum()
_MODEL_SIZES = np.array([len(part) for part in _MODEL_PARTS])


def _rates_by_color(part: tuple[Cord, ...]) -> tuple[np.ndarray, np.ndarray]:
    # Equality of full color codes, with separate coverage for each lag.
    rates, coverage = [], []
    for lag in (1, 2):
        pairs = list(zip(part, part[lag:]))
        known = [(a, b) for a, b in pairs if a.color_is_known and b.color_is_known]
        rates.append(sum(a.color_pattern == b.color_pattern for a, b in known) / max(1, len(known)))
        coverage.append(len(known) / max(1, len(pairs)))
    return np.array(rates), np.array(coverage)


_MODEL_COLOR = np.array([_rates_by_color(part)[0] for part in _MODEL_PARTS[:4]])
_MODEL_COLOR_MASK = np.array([[len(part) > lag for lag in (1, 2)] for part in _MODEL_PARTS[:4]])


@dataclass(frozen=True)
class Alignment:
    parts: tuple[tuple[Cord, ...], ...]
    dimensions: dict[str, float]
    score: float
    windows: int
    p_value: float
    null_mean: float
    null_95: float
    null: tuple[float, ...]


def align(record: Record, rng: np.random.Generator, permutations: int = 999,
          weights: dict[str, float] | None = None) -> Alignment | None:
    grouped = groups(record)
    sizes = [len(group) for group in grouped]
    complete = [bool(group[0].group_id) and all(cord.observed for cord in group) for group in grouped]
    windows = []
    for first in range(len(grouped) - 5):
        if not all(complete[first:first + 4]) or sum(n >= 2 for n in sizes[first:first + 4]) < 3:
            continue
        for end in range(first + 4, min(first + 8, len(grouped) - 1)):
            if max(sizes[end:end + 2]) <= 3 and all(complete[end:end + 2]):
                windows.append((*range(first, first + 4), end, end + 1))
    if not windows:
        return None

    columns = np.array(windows)
    used = np.unique(columns)
    observed = [cord for cord in record.top_level if cord.observed]
    value_index = {cord.cord_id: i for i, cord in enumerate(observed)}
    values = np.array([cord.value for cord in observed])
    shuffled = np.broadcast_to(values, (permutations + 1, len(values))).copy()
    shuffled[1:] = rng.permuted(shuffled[1:], axis=1)
    metrics = [_profiles(shuffled[:, [value_index[cord.cord_id] for cord in grouped[i]]]) for i in used]
    totals, profiles, repetition = (np.stack(metric, axis=1) for metric in zip(*metrics))
    index = np.searchsorted(used, columns)

    # TV distance of the six component shares. Also compare the two block sums
    # explicitly using their real (asymmetric) memberships and proportions.
    totals = totals[:, index]
    total = totals.sum(axis=2)
    fractions = totals / np.maximum(total[..., None], 1)
    state = fractions[..., [0, 1, 4]].sum(axis=2)
    state_reference = _MODEL_FRACTIONS[[0, 1, 4]].sum()
    deviation = fractions - _MODEL_FRACTIONS
    contrast = np.maximum(0, 1 - np.linalg.norm(deviation, axis=2)
                          / np.linalg.norm(_MODEL_FRACTIONS - 1 / len(_MODEL_FRACTIONS)))
    ratios = (.50 * (1 - np.abs(deviation).sum(axis=2) / 2)
              + .15 * (1 - np.abs(state - state_reference)) + .35 * contrast)
    # Four internal profiles only. Single-cord profiles carry no information.
    ordinal = 1 - np.abs(profiles[:, index[:, :4]] - _MODEL_PROFILES[:4]).mean(axis=(2, 3))
    sizes = np.array(sizes)[columns]
    structure = np.minimum(sizes, _MODEL_SIZES) / np.maximum(sizes, _MODEL_SIZES)
    structure = structure.mean(axis=1)

    # Numeric recurrence includes both intra-group lag 1/2 and the equality
    # between the two 800 components and between the two closing 500s.
    lag_score = 1 - np.abs(repetition[:, index[:, :4]] - _MODEL_REPETITION[:4]).mean(axis=(2, 3))
    recurrence = (.60 * lag_score + .20 * (totals[..., 0] == totals[..., 2])
                  + .20 * (totals[..., 4] == totals[..., 5]))
    color = []
    for window in windows:
        rates, coverage = (np.stack(metric) for metric in zip(*[
            _rates_by_color(grouped[i]) for i in window[:4]
        ]))
        a, b = (grouped[i][0] for i in window[-2:])
        closes = a.color_is_known and b.color_is_known and a.color_pattern != b.color_pattern
        color.append(.80 * ((1 - np.abs(rates - _MODEL_COLOR)) * coverage)[_MODEL_COLOR_MASK].mean()
                     + .20 * closes)

    dimensions = dict(zip(WEIGHTS, (ratios, ordinal, structure, recurrence, np.array(color))))
    weights = WEIGHTS if weights is None else weights
    scores = sum(weights[key] * dimensions[key] for key in WEIGHTS) / sum(weights.values())
    scores[total <= 0] = -1
    best = int(scores[0].argmax())
    score = float(scores[0, best])
    if score < 0:
        return None
    null = scores[1:].max(axis=1)
    return Alignment(
        parts=tuple(grouped[i] for i in windows[best]),
        dimensions={key: float(metric[0, best] if metric.ndim == 2 else metric[best])
                    for key, metric in dimensions.items()},
        score=score,
        windows=len(windows),
        p_value=empirical_p(score, null) if permutations else float("nan"),
        null_mean=float(null.mean()) if permutations else float("nan"),
        null_95=float(np.quantile(null, .95)) if permutations else float("nan"),
        null=tuple(null),
    )
