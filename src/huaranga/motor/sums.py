"""Grafo de relaciones de suma de un registro (evidencia contable complementaria).

Tipos de relación detectados (solo con valores registrados; un vacío nunca cuenta como 0):
- children: una cuerda es igual a la suma de TODAS sus subsidiarias.
- group: la suma de un grupo OKR de colgantes es igual al valor de otra cuerda
  (colgante fuera del grupo o cuerda superior).
- segment: un tramo contiguo de colgantes suma exactamente el valor de una cuerda superior
  (clasificación T o nivel -1).

El modelo de Huánuco es un registro de reparto con totales implícitos (800, 300, 400,
1500, 4000); este módulo mide si un quipu del corpus hace explícitas sus sumas, lo que
indica un registro contable jerárquico.
"""

from __future__ import annotations

from dataclasses import dataclass

from .load import Cord, Record

MIN_TOTAL = 10  # sumas pequeñas (p. ej. 1+1=2) son demasiado probables por azar
MAX_SEGMENT = 30


@dataclass
class SumRelation:
    kind: str  # children | group | segment
    total: Cord
    parts: list[Cord]

    @property
    def value(self) -> int:
        return int(self.total.value or 0)

    def describe(self) -> str:
        def lab(c: Cord) -> str:
            return f"#{c.order}" if c.level == 1 else f"{c.cord_id.split(':')[-1]}(n{c.level})"

        parts = " + ".join(str(p.value) for p in self.parts)
        span = f"{lab(self.parts[0])}–{lab(self.parts[-1])}" if len(self.parts) > 1 else lab(self.parts[0])
        return f"[{self.kind}] {span}: {parts} = {self.value} → {lab(self.total)}"


def _ok(c: Cord) -> bool:
    return c.value is not None


def find_sum_relations(rec: Record) -> list[SumRelation]:
    rels: list[SumRelation] = []

    for c in rec.cords:
        if c.children and _ok(c) and all(_ok(k) for k in c.children) and len(c.children) >= 2:
            if c.value >= MIN_TOTAL and sum(k.value for k in c.children) == c.value:
                rels.append(SumRelation("children", c, list(c.children)))

    pend = rec.pendants
    by_value: dict[int, list[Cord]] = {}
    for c in pend + rec.tops:
        if _ok(c) and c.value >= MIN_TOTAL:
            by_value.setdefault(c.value, []).append(c)

    groups: dict[int, list[Cord]] = {}
    for c in pend:
        if c.group_id is not None and c.group_id > 0:
            groups.setdefault(c.group_id, []).append(c)
    for members in groups.values():
        if len(members) < 2 or not all(_ok(c) for c in members):
            continue
        s = sum(c.value for c in members)
        ids = {c.cord_id for c in members}
        for target in by_value.get(s, []):
            if target.cord_id not in ids:
                rels.append(SumRelation("group", target, members))
                break

    tops = [c for c in pend + rec.tops if c.is_top and _ok(c) and c.value >= MIN_TOTAL]
    if tops:
        plain = pend
        seen = {(r.total.cord_id, tuple(p.cord_id for p in r.parts)) for r in rels}
        for t in tops:
            for a in range(len(plain)):
                s = 0
                for b in range(a, min(len(plain), a + MAX_SEGMENT)):
                    # un tramo no cruza cuerdas superiores ni datos ausentes
                    if not _ok(plain[b]) or plain[b].is_top:
                        break
                    s += plain[b].value
                    if s > t.value:
                        break
                    if s == t.value and b > a:
                        parts = plain[a : b + 1]
                        k = (t.cord_id, tuple(p.cord_id for p in parts))
                        if k not in seen:
                            seen.add(k)
                            rels.append(SumRelation("segment", t, parts))
    return rels


def sum_depth(rels: list[SumRelation]) -> int:
    """Profundidad máxima de sumas encadenadas (suma de sumas)."""
    children: dict[str, set[str]] = {}
    for r in rels:
        children.setdefault(r.total.cord_id, set()).update(p.cord_id for p in r.parts)
    memo: dict[str, int] = {}

    def depth(cid: str, stack: frozenset) -> int:
        if cid in memo:
            return memo[cid]
        if cid not in children or cid in stack:
            return 0
        d = 1 + max(depth(k, stack | {cid}) for k in children[cid])
        memo[cid] = d
        return d

    return max((depth(c, frozenset()) for c in children), default=0)
