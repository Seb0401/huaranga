"""Reconstruct the registered order and export its exact SVG coordinates."""

from __future__ import annotations

from html import escape
from math import log1p

from .alignment import Alignment, ROLES, groups
from .model import Record

PALETTE = ("#147e76", "#007682", "#ac5b1c", "#9a4119", "#146963", "#8f4917")


def reconstruction(record: Record, match: Alignment | None, links: list[tuple]) -> tuple[str, dict]:
    roles = {cord.cord_id: i for i, part in enumerate(match.parts) for cord in part} if match else {}
    x = 24
    positions = {}
    for part in groups(record):
        for cord in part:
            y = 78 + 12 * log1p(cord.value) if cord.observed else 102
            positions[cord.cord_id] = [x, y]
            x += 21
        x += 10
    width = max(420, x + 14)
    height = max(195, round(max(y for _, y in positions.values())) + 36)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" role="img" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}"><title>{escape(record.quipu_id)} · orden registrado</title>',
           f'<rect width="{width}" height="{height}" fill="#faf7f0"/>',
           f'<path d="M12 66 H{width - 12}" stroke="#4c4238" stroke-width="3"/>']
    boxes = {}
    for cord in record.top_level:
        cx, y = positions[cord.cord_id]
        role = roles.get(cord.cord_id)
        color = PALETTE[role] if role is not None else "#6a645f"
        dash = '' if cord.observed else ' stroke-dasharray="4 4" opacity=".60"'
        boxes[cord.cord_id] = [cx - 5, 65, 10, round(y - 61, 2)]
        detail = (f'{cord.cord_id} · posición {cord.recorded_order} · '
                  f'{cord.value if cord.observed else cord.value_status} · {cord.color_pattern or "sin color"}')
        svg.append(f'<g data-cord-id="{escape(cord.cord_id, quote=True)}"><title>{escape(detail)}</title>'
                   f'<path d="M{cx} 66 V{y:.2f}" stroke="{color}" stroke-width="3"{dash}/>'
                   f'<text x="{cx}" y="{y + 13:.2f}" fill="{color}" font-size="8" '
                   f'text-anchor="middle">{cord.recorded_order}</text></g>')
    for i, part in enumerate(match.parts if match else ()):
        x0 = positions[part[0].cord_id][0] - 8
        x1 = positions[part[-1].cord_id][0] + 8
        svg.append(f'<path d="M{x0} 55 V49 H{x1} V55" fill="none" stroke="{PALETTE[i]}"/>'
                   f'<text x="{(x0 + x1) / 2}" y="43" text-anchor="middle" fill="{PALETTE[i]}" '
                   f'font-size="9">{ROLES[i][0]}{ROLES[i][-1]}</text>')
    for link in links:
        if not all(c.cord_id in positions for c in link):
            continue
        a = positions[link[0].cord_id][0]
        b = positions[link[-1].cord_id][0]
        span = min(32, abs(a - b) / 2)
        svg.append(f'<path d="M{a} 65 Q{(a + b) / 2} {65 - span} {b} 65" fill="none" '
                   'stroke="#92345d" stroke-width="2"/>')
    svg.append('</svg>')
    return ''.join(svg), boxes
