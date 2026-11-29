"""Rank catalogue records against the organisational model of Huánuco.

The output deliberately keeps five things apart, because collapsing them into a
single "similarity" number would be a category error:

``structural``   how much the record's organisation resembles the model
``quality``      how much of the record is actually measured
``evidence``     whether the structure is unusual for that record's own values
``predictive``   whether colour helps reconstruct hidden values in that record
``context``      provenance, museum, catalogue classification (never scored)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from .chromatic import ChromaticAssociation
from .loader import load_inventory
from .model import Record
from .prediction import prediction_report
from .signature import (
    DEFAULT_WEIGHTS,
    NullCalibration,
    Signature,
    calibrate,
    compute_signature,
)


@dataclass
class RankedRecord:
    signature: Signature
    calibration: NullCalibration | None = None
    provenance: str = "UNKNOWN"
    museum: str = "UNKNOWN"
    alias: str = ""
    kh_ids: tuple[str, ...] = ()
    classification_totals: int = 0

    @property
    def quipu_id(self) -> str:
        return self.signature.quipu_id

    def as_row(self) -> dict[str, object]:
        row: dict[str, object] = dict(self.signature.as_dict())
        row.update(
            {
                "provenance": self.provenance,
                "museum": self.museum,
                "alias": self.alias,
                "kh_ids": ";".join(self.kh_ids),
                "classification_totals": self.classification_totals,
            }
        )
        if self.calibration is not None:
            row.update(
                {
                    "null_mean": round(self.calibration.null_mean, 4),
                    "null_sd": round(self.calibration.null_sd, 4),
                    "z": round(self.calibration.z, 3),
                    "p_value": round(self.calibration.p_value, 5),
                }
            )
        return row


def _kh_ids(raw: object) -> tuple[str, ...]:
    import json

    try:
        values = json.loads(str(raw or "[]"))
    except (TypeError, ValueError):
        return ()
    return tuple(str(value) for value in values)


def rank_records(
    records: Iterable[Record],
    inventory: dict[str, dict[str, object]],
    *,
    weights: dict[str, float] | None = None,
    min_top: int = 8,
    min_completeness: float = 0.5,
    calibrate_top: int = 80,
    n_permutations: int = 200,
    seed: int = 20261128,
) -> list[RankedRecord]:
    weights = weights or DEFAULT_WEIGHTS
    ranked: list[RankedRecord] = []
    for record in records:
        if len(record.top_level) < min_top:
            continue
        if record.top_level_completeness < min_completeness:
            continue
        signature = compute_signature(record, weights=weights)
        inventory_row = inventory.get(record.quipu_id, {})
        ranked.append(
            RankedRecord(
                signature=signature,
                provenance=str(inventory_row.get("provenance") or "UNKNOWN"),
                museum=str(inventory_row.get("museum") or "UNKNOWN"),
                alias=str(inventory_row.get("alias") or ""),
                kh_ids=_kh_ids(inventory_row.get("okr_ids")),
                classification_totals=sum(
                    1
                    for cord in record.cords
                    if cord.classification and "T" in cord.classification
                ),
            )
        )

    ranked.sort(key=lambda item: item.signature.composite, reverse=True)

    by_key = {(record.quipu_id, record.record_index): record for record in records}
    for item in ranked[:calibrate_top]:
        record = by_key[(item.signature.quipu_id, item.signature.record_index)]
        item.calibration = calibrate(
            record,
            item.signature,
            n_permutations=n_permutations,
            seed=seed,
            weights=weights,
        )
    return ranked


def summarise_top(
    ranked: list[RankedRecord], n: int = 5
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for position, item in enumerate(ranked[:n], start=1):
        row = item.as_row()
        row["rank"] = position
        rows.append(row)
    return rows
