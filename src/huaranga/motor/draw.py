"""Dibujo SVG de un registro (estilo de la guía oficial) con el alineamiento resaltado."""

from __future__ import annotations

from html import escape

from .load import Cord, Record

# Aproximación visual de códigos de color OKR/Ascher (solo para dibujar).
OKR_HEX = {
    "W": "#efe9dc", "AB": "#9a6a3a", "MB": "#8b4a2b", "KB": "#4b2e1a", "YB": "#c99a4b",
    "LB": "#c8a06a", "NB": "#7a5230", "HB": "#b07040", "DB": "#5a3a20", "RB": "#9b3b2b",
    "B": "#3f6fa8", "BB": "#26364f", "BG": "#2f6b5a", "GG": "#7d8a7a", "G": "#5a9a6a",
    "YG": "#a8a85a", "RL": "#b23a3a", "R": "#b33", "BL": "#222", "KG": "#4a5a4a",
}
KIND_COLOR = {"exact": "#1f8a4c", "approx": "#c58a12", "mismatch": "#b3412f", "missing": "#888"}


def _hex(code: str | None) -> list[str]:
    if not code:
        return ["#bbb"]
    parts = [p for p in code.replace("-", ":").split(":") if p]
    return [OKR_HEX.get(p, "#a89a88") for p in parts] or ["#bbb"]


def _cord_line(x: float, y0: float, y1: float, color: str | None, width: float = 4) -> str:
    cols = _hex(color)
    if len(cols) == 1:
        return f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{cols[0]}" stroke-width="{width}"/>'
    out = [f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{cols[0]}" stroke-width="{width}"/>']
    out.append(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{cols[1]}" '
               f'stroke-width="{width}" stroke-dasharray="6 6"/>')
    return "".join(out)


def record_svg(rec: Record, matches: list[dict] | None = None, window: tuple[int, int] | None = None,
               title: str | None = None, dark: bool = False) -> str:
    """Dibuja los colgantes (y subsidiarias de primer nivel) de `rec`.

    matches: lista de dicts (asdict(Match)) para resaltar cuerdas alineadas.
    window: (desde, hasta) índices 0-based de colgantes a dibujar.
    """
    pend = rec.pendants
    lo, hi = window if window else (0, len(pend))
    lo, hi = max(0, lo), min(len(pend), hi)
    shown = pend[lo:hi]
    mby = {m["j"]: m for m in (matches or [])}
    fg = "#e8e2d6" if dark else "#2b2118"
    sub = "#a99" if dark else "#7a6a5a"

    step, gap = 22, 14
    xs, x = [], 30.0
    for k, c in enumerate(shown):
        if k and c.group_id != shown[k - 1].group_id:
            x += gap
        xs.append(x)
        x += step
    width = int(x + 20)
    top_y, prim_y, end_y = 150, 170, 330
    h = 420
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" '
           f'height="{h}" font-family="system-ui, sans-serif">',
           f'<rect width="100%" height="100%" rx="8" fill="{"#1d1814" if dark else "#faf6ee"}"/>']
    if title:
        svg.append(f'<text x="10" y="18" font-size="13" font-weight="600" fill="{fg}">{escape(title)}</text>')
    svg.append(f'<line x1="16" y1="{prim_y}" x2="{width - 10}" y2="{prim_y}" stroke="{sub}" stroke-width="6" '
               f'stroke-linecap="round"/>')
    for k, (c, cx) in enumerate(zip(shown, xs)):
        j = lo + k
        m = mby.get(j)
        if c.is_top:
            svg.append(_cord_line(cx, prim_y, prim_y - 70, c.color))
        else:
            svg.append(_cord_line(cx, prim_y, end_y, c.color))
            for s_i, s in enumerate(c.children[:3]):
                sx = cx + 5 + s_i * 3
                svg.append(f'<path d="M{cx} {prim_y + 30 + s_i * 8} L{sx} {prim_y + 38 + s_i * 8} '
                           f'L{sx} {end_y - 30}" fill="none" stroke="{_hex(s.color)[0]}" stroke-width="2"/>')
        if m:
            kc = KIND_COLOR.get(m["kind"], "#888")
            svg.append(f'<rect x="{cx - 9}" y="{prim_y + 4}" width="18" height="{end_y - prim_y - 2}" '
                       f'fill="none" stroke="{kc}" stroke-width="2" rx="4"/>')
            label = escape(m["service"][:26])
            svg.append(f'<text transform="translate({cx + 4},{top_y - 6}) rotate(-60)" font-size="10" '
                       f'fill="{kc}">{label} ({m["model_value"]})</text>')
        val = "·" if c.value is None else str(c.value)
        svg.append(f'<text x="{cx}" y="{end_y + 16}" font-size="11" text-anchor="middle" '
                   f'font-weight="700" fill="{fg}">{val}</text>')
        svg.append(f'<text x="{cx}" y="{end_y + 30}" font-size="8" text-anchor="middle" '
                   f'fill="{sub}">#{c.order}</text>')
        svg.append(f'<text x="{cx}" y="{end_y + 42}" font-size="8" text-anchor="middle" '
                   f'fill="{sub}">{escape(c.color or "")}</text>')
    svg.append("</svg>")
    return "".join(svg)


def window_for(matches: list[dict], n: int, pad: int = 4, max_len: int = 70) -> tuple[int, int]:
    if not matches:
        return 0, min(n, max_len)
    lo = max(0, matches[0]["j"] - pad)
    hi = min(n, matches[-1]["j"] + pad + 1)
    return lo, min(hi, lo + max_len)
