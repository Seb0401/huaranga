"""Read the Open Quipu Medium edition into the domain model.

Only the Medium SQLite edition is used as the primary source because it is the
only one that keeps the full hierarchy (``parent_cord_id``) together with
``value_status``.  The Large edition is read separately for physical attributes
(twist, thickness, knot type) and never merged silently.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

from .model import Cord, Record, ordered

CORD_COLUMNS = (
    "cord_id",
    "quipu_id",
    "record_index",
    "recorded_order",
    "total_value",
    "value_status",
    "color_pattern",
    "color_status",
    "okr_level",
    "parent_cord_id",
    "okr_classification",
    "okr_group_id",
    "group_spacing_cm",
)

QUIPU_COLUMNS = ("quipu_id", "alias", "museum", "provenance", "okr_ids", "image_url")


def _connect(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def load_cords(path: str | Path) -> dict[tuple[str, int], Record]:
    """Load every catalogue record, keyed by ``(quipu_id, record_index)``."""
    conn = _connect(path)
    try:
        rows = conn.execute(
            f"SELECT {', '.join(CORD_COLUMNS)} FROM cord"
        ).fetchall()
    finally:
        conn.close()

    grouped: dict[tuple[str, int], list[Cord]] = {}
    for row in rows:
        recorded_order = row["recorded_order"]
        if recorded_order is None:
            # 0 rows in Medium, but never invent a position.
            raise ValueError(f"cord without recorded_order: {row['cord_id']}")
        cord = Cord(
            cord_id=row["cord_id"],
            quipu_id=row["quipu_id"],
            record_index=row["record_index"],
            recorded_order=int(recorded_order),
            value=row["total_value"],
            value_status=row["value_status"],
            color_pattern=row["color_pattern"],
            color_status=row["color_status"],
            level=int(row["okr_level"]),
            parent_cord_id=row["parent_cord_id"],
            classification=row["okr_classification"],
            group_id=row["okr_group_id"],
            group_spacing_cm=row["group_spacing_cm"],
        )
        grouped.setdefault((cord.quipu_id, cord.record_index), []).append(cord)

    return {
        key: Record(quipu_id=key[0], record_index=key[1], cords=ordered(cords))
        for key, cords in grouped.items()
    }


def load_inventory(path: str | Path) -> dict[str, dict[str, object]]:
    """Load the quipu inventory (provenance, museum, KH ids, image link)."""
    conn = _connect(path)
    try:
        rows = conn.execute(
            f"SELECT {', '.join(QUIPU_COLUMNS)} FROM quipu"
        ).fetchall()
    finally:
        conn.close()
    return {row["quipu_id"]: dict(row) for row in rows}


def load_okr_quipu_ids(path: str | Path) -> dict[str, list[str]]:
    """Map ``quipu_id`` to the Open Khipu Repository numeric ids."""
    import json

    inventory = load_inventory(path)
    mapping: dict[str, list[str]] = {}
    for quipu_id, row in inventory.items():
        raw = row.get("okr_ids") or "[]"
        try:
            mapping[quipu_id] = [str(item) for item in json.loads(raw)]
        except (TypeError, ValueError):
            mapping[quipu_id] = []
    return mapping


def records_with_top_level(
    records: Iterable[Record], minimum: int = 1
) -> list[Record]:
    return [rec for rec in records if len(rec.top_level) >= minimum]
