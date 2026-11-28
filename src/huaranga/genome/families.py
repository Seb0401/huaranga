"""Catalogue dependencies for splitting validation and selecting distinct pieces."""

from __future__ import annotations

import json

from .pairs import collection_family

_AS033 = {f"KH{i:04d}" for i in range(35, 42)}
_ARCHIVES = {"incahuasi", "puruchuco"}


def kh_ids(row: dict[str, object]) -> tuple[str, ...]:
    return tuple(json.loads(str(row.get("okr_ids") or "[]")))


def families(inventory: dict[str, dict[str, object]]) -> dict[str, str]:
    parents = {qid: qid for qid in inventory}
    seen: dict[str, str] = {}

    def root(qid: str) -> str:
        while parents[qid] != qid:
            qid = parents[qid]
        return qid

    for qid, row in sorted(inventory.items()):
        ids = kh_ids(row)
        alias = collection_family(str(row.get("alias") or ""))
        keys = [f"id:{identifier}" for identifier in ids]
        if alias != "UNKNOWN":
            keys.append(f"alias:{alias}")
        if _AS033.intersection(ids):
            keys.append("collection:AS033")
        site = str(row.get("provenance") or "").strip().casefold()
        if site in _ARCHIVES:
            keys.append(f"archive:{site}")
        for key in keys:
            other = seen.setdefault(key, qid)
            parents[root(qid)] = root(other)
    return {qid: root(qid) for qid in inventory}
