"""The Huánuco reference ficha (QU1001), encoded exactly as published.

Source: https://hackatonquipu.com/bases#ficha-huanuco and
``recursos/huanuco/cords.csv``.  This is a **modern reconstruction**, not an
archaeological quipu, and it is not part of the 600-record corpus.  It is kept
here only as a positive control for the signature: a measure of structural
distance to the model must place the model itself at the top.

Block assignment follows the official note:

    state  = cords 1-2, 3-6, 25   -> (800 + 700) + 500 = 2000
    local  = cords 7-12, 13-21, 26 -> (800 + 580) + 500 = 1880
    cords 22-24 are preserved in the ficha but excluded from those sums.

The 4 000 tributaries of the administrative reference are *not* a sum of the
reconstruction; they are four waranqas and must not be used as a target total.
"""

from __future__ import annotations

from .model import Cord, Record

# (order, value, colour, level, parent order, group, spacing_cm)
_CORDS: tuple[tuple[int, int, str, int, int | None, int, float | None], ...] = (
    (1, 400, "W", 1, None, 1, 2.0),
    (2, 400, "W:KB", 1, None, 1, 2.0),
    (3, 150, "KB", 1, None, 2, 4.0),
    (3, 10, "BL", 2, 3, 2, None),
    (4, 150, "KB", 1, None, 2, 4.0),
    (4, 20, "BL", 2, 4, 2, None),
    (5, 200, "W", 1, None, 2, 4.0),
    (6, 200, "W", 1, None, 2, 4.0),
    (7, 120, "AB", 1, None, 3, 2.0),
    (8, 60, "AB", 1, None, 3, 2.0),
    (9, 120, "AB", 1, None, 3, 2.0),
    (10, 60, "AB", 1, None, 3, 2.0),
    (11, 400, "W", 1, None, 3, 2.0),
    (12, 40, "W", 1, None, 3, 2.0),
    (13, 240, "AB", 1, None, 4, 3.0),
    (14, 40, "W", 1, None, 4, 3.0),
    (15, 40, "W", 1, None, 4, 3.0),
    (16, 40, "W", 1, None, 4, 3.0),
    (17, 60, "W", 1, None, 4, 3.0),
    (18, 40, "AB", 1, None, 4, 3.0),
    (19, 40, "W", 1, None, 4, 3.0),
    (20, 40, "W", 1, None, 4, 3.0),
    (21, 40, "W", 1, None, 4, 3.0),
    (22, 68, "BL", 1, None, 5, 6.0),
    (23, 40, "GG", 1, None, 5, 6.0),
    (24, 40, "GG", 1, None, 5, 6.0),
    (25, 500, "W", 1, None, 6, 2.0),
    (26, 500, "W:KB", 1, None, 7, None),
)

BLOCKS = {
    "state": (1, 2, 3, 4, 5, 6, 25),
    "local": (7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 26),
    "excluded": (22, 23, 24),
}

EXPECTED_BLOCK_SUMS = {"state": 2000, "local": 1880, "excluded": 148}
ADMINISTRATIVE_REFERENCE = 4000


def reference_record() -> Record:
    cords: list[Cord] = []
    for order, value, color, level, parent_order, group, spacing in _CORDS:
        suffix = "" if level == 1 else f".{order}"
        cord_id = f"huanuco:cord:{order}{suffix}" if level == 1 else f"huanuco:cord:{parent_order}.1"
        cords.append(
            Cord(
                cord_id=cord_id,
                quipu_id="QU1001",
                record_index=1,
                recorded_order=order if level == 1 else 1,
                value=value,
                value_status="available",
                color_pattern=color,
                color_status="complete",
                level=level,
                parent_cord_id=None if parent_order is None else f"huanuco:cord:{parent_order}",
                classification=None,
                group_id=group,
                group_spacing_cm=spacing,
            )
        )
    return Record(quipu_id="QU1001", record_index=1, cords=tuple(cords))


def block_sums() -> dict[str, int]:
    """Recompute the published block totals from the encoded cords."""
    record = reference_record()
    out: dict[str, int] = {}
    for block, orders in BLOCKS.items():
        total = 0
        for cord in record.top_level:
            if cord.recorded_order in orders:
                total += int(cord.value)
        out[block] = total
    return out
