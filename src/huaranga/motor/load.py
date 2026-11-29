"""Carga de la edición Medium de Open Quipu (quipus.sqlite).

Unidad de trabajo: un *registro* = (quipu_id, record_index). Un mismo QU puede
agrupar varias fichas KH; nunca se mezclan.

Reglas de datos (ver guía oficial "Cómo reconstruir un quipu"):
- total_value NULL significa "sin dato" (no_knots, omitted_knots, invalid_contribution),
  nunca cero. Se representa como None.
- Las cuerdas colgantes (okr_level = 1) se ordenan por recorded_order.
- Las cuerdas superiores tienen okr_level = -1 o clasificación 'T'.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

DB_CANDIDATES = (Path("data/quipus.sqlite"), Path("quipus.sqlite"))


def find_db(path: str | Path | None = None) -> Path:
    """Devuelve la ruta a la base Medium; falla con un mensaje claro si no existe."""
    if path is not None:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"No existe la base: {p}")
        return p
    for p in DB_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError(
        "No se encontró quipus.sqlite (edición Medium). "
        "Colóquelo en data/quipus.sqlite o indique --db."
    )


MEDIUM_URL = "https://github.com/open-quipu/quipus/raw/refs/heads/main/medium/quipus.sqlite"


def ensure_db(target: str | Path = "data/quipus.sqlite") -> Path:
    """Devuelve la base local; si no existe, la descarga de la fuente oficial pública.

    No redistribuimos el corpus: se obtiene siempre desde el repositorio Open Quipu.
    """
    try:
        return find_db()
    except FileNotFoundError:
        pass
    import urllib.request

    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".part")
    urllib.request.urlretrieve(MEDIUM_URL, tmp)
    with open(tmp, "rb") as f:
        if f.read(16) != b"SQLite format 3\x00":
            tmp.unlink(missing_ok=True)
            raise RuntimeError("La descarga no es una base SQLite válida")
    tmp.replace(target)
    return target


@dataclass
class Cord:
    cord_id: str
    level: int
    order: int | None
    value: int | None  # None = sin dato (NO es cero)
    value_status: str
    color: str | None
    color_status: str
    parent_id: str | None
    classification: str | None
    group_id: int | None
    spacing_cm: float | None
    label: str | None = None  # solo para registros sintéticos (servicio del modelo)
    children: list["Cord"] = field(default_factory=list, repr=False)

    @property
    def is_top(self) -> bool:
        return self.level < 0 or self.classification == "T"


@dataclass
class Record:
    quipu_id: str
    record_index: int
    kh_id: str | None
    alias: str | None
    museum: str | None
    provenance: str | None
    image_url: str | None
    cords: list[Cord]
    synthetic: bool = False

    def __post_init__(self) -> None:
        self.by_id = {c.cord_id: c for c in self.cords}
        for c in self.cords:
            c.children = []
        for c in self.cords:
            if c.parent_id and c.parent_id in self.by_id:
                self.by_id[c.parent_id].children.append(c)
        for c in self.cords:
            c.children.sort(key=lambda x: (x.order is None, x.order or 0, x.cord_id))
        self.pendants = sorted(
            (c for c in self.cords if c.level == 1),
            key=lambda c: (c.order is None, c.order or 0, c.cord_id),
        )
        self.tops = [c for c in self.cords if c.level == -1]

    @property
    def key(self) -> str:
        return f"{self.quipu_id}/{self.kh_id or self.record_index}"

    @property
    def level_counts(self) -> dict[int, int]:
        out: dict[int, int] = {}
        for c in self.cords:
            out[c.level] = out.get(c.level, 0) + 1
        return dict(sorted(out.items()))


_CORD_SQL = """
SELECT cord_id, quipu_id, record_index, okr_level, recorded_order, total_value,
       value_status, color_pattern, color_status, parent_cord_id,
       okr_classification, okr_group_id, group_spacing_cm
FROM cord
"""


def load_records(db: str | Path | None = None) -> list[Record]:
    """Carga todos los registros (QU, ficha KH) con sus cuerdas."""
    path = find_db(db)
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    try:
        quipus = {
            row[0]: row
            for row in con.execute(
                "SELECT quipu_id, alias, museum, provenance, okr_ids, image_url FROM quipu"
            )
        }
        grouped: dict[tuple[str, int], list[Cord]] = {}
        for r in con.execute(_CORD_SQL):
            cord = Cord(
                cord_id=r[0],
                level=r[3],
                order=r[4],
                value=r[5],
                value_status=r[6],
                color=r[7],
                color_status=r[8],
                parent_id=r[9],
                classification=r[10],
                group_id=r[11],
                spacing_cm=r[12],
            )
            grouped.setdefault((r[1], r[2]), []).append(cord)
    finally:
        con.close()

    records = []
    for (qid, idx), cords in sorted(grouped.items()):
        q = quipus[qid]
        okr_ids = json.loads(q[4] or "[]")
        kh = okr_ids[idx - 1] if 0 < idx <= len(okr_ids) else None
        records.append(
            Record(
                quipu_id=qid,
                record_index=idx,
                kh_id=kh,
                alias=q[1],
                museum=q[2],
                provenance=q[3],
                image_url=q[5],
                cords=cords,
            )
        )
    return records


def get_record(records: list[Record], key: str) -> Record:
    """Busca por 'QU0001/KH0002', 'QU0001' (primera ficha) o 'KH0002'."""
    for r in records:
        if key in (r.key, r.kh_id) or (key == r.quipu_id and r.record_index == 1):
            return r
    raise KeyError(key)
