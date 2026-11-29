"use client";

import { useId, useState } from "react";
import { cordColors, KIND_COLOR, KIND_LABEL } from "@/lib/colors";

export type DrawCord = {
  value: number | null;
  color: string | null;
  label?: string;
  sub?: string;
  kind?: string; // exact | approx | mismatch | missing
  dim?: boolean;
  groupStart?: boolean;
  children?: number;
  tag?: string; // texto bajo la cuerda (p. ej. #ordinal)
  band?: string; // color de banda superior (bloque del modelo)
};

const KNOT_ROWS = 4; // millares, centenas, decenas, unidades
const TOP = 34;
const ROW_GAP = 34;

function digits(v: number) {
  const out: number[] = [];
  let x = Math.abs(Math.round(v));
  for (let k = 0; k < 6; k++) { out.push(x % 10); x = Math.floor(x / 10); }
  return out; // out[0] unidades
}

/** Nudos al estilo inca: grupos de nudos simples por potencia de 10, nudo largo en las unidades. */
function Knots({ x, value, color }: { x: number; value: number; color: string }) {
  const d = digits(value);
  const shapes: React.ReactNode[] = [];
  for (let k = KNOT_ROWS - 1; k >= 0; k--) {
    const n = d[k] + (k === KNOT_ROWS - 1 ? d.slice(KNOT_ROWS).reduce((a, b, i) => a + b * 10 ** (i + 1), 0) : 0);
    if (!n) continue;
    const yRow = TOP + 10 + (KNOT_ROWS - 1 - k) * ROW_GAP;
    if (k === 0) {
      const h = 5 + n * 2.4;
      shapes.push(<rect key={k} x={x - 3.6} y={yRow} width={7.2} height={h} rx={3.6} fill={color} stroke="rgba(0,0,0,.45)" strokeWidth={0.8} />);
    } else {
      const shown = Math.min(n, 9);
      for (let i = 0; i < shown; i++) {
        shapes.push(<circle key={`${k}-${i}`} cx={x} cy={yRow + i * 3.6} r={3.3} fill={color} stroke="rgba(0,0,0,.35)" strokeWidth={0.6} />);
      }
    }
  }
  return <g>{shapes}</g>;
}

export function QuipuSvg({
  cords, height = 230, spacing = 24, showKinds = true, animate = true, onHover, selected, className,
}: {
  cords: DrawCord[]; height?: number; spacing?: number; showKinds?: boolean; animate?: boolean;
  onHover?: (i: number | null) => void; selected?: number | null; className?: string;
}) {
  const uid = useId().replace(/:/g, "");
  const [hover, setHover] = useState<number | null>(null);
  const xs: number[] = [];
  let x = 26;
  cords.forEach((c, i) => {
    if (i > 0 && c.groupStart) x += spacing * 0.6;
    xs.push(x);
    x += spacing;
  });
  const width = x + 10;
  const cordEnd = height - (showKinds ? 46 : 22);
  const active = hover ?? selected ?? null;

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className={className} role="img"
      style={{ width: "100%", minWidth: Math.round(width * 0.8), maxWidth: Math.round(width * 1.5), height: "auto", display: "block", margin: "0 auto" }}
      aria-label="Dibujo de cuerdas del quipu">
      <defs>
        <linearGradient id={`prim-${uid}`} x1="0" x2="1">
          <stop offset="0" stopColor="var(--cord-primary)" stopOpacity=".5" />
          <stop offset=".5" stopColor="var(--cord-primary)" />
          <stop offset="1" stopColor="var(--cord-primary)" stopOpacity=".5" />
        </linearGradient>
      </defs>
      {/* cuerda principal */}
      <path d={`M6 ${TOP - 12} Q ${width / 2} ${TOP - 4} ${width - 4} ${TOP - 12}`} stroke={`url(#prim-${uid})`} strokeWidth={6} fill="none" strokeLinecap="round" />
      {cords.map((c, i) => {
        const cx = xs[i];
        const cols = cordColors(c.color);
        const len = cordEnd - TOP + 10;
        const op = c.dim ? 0.28 : 1;
        const isActive = active === i;
        return (
          <g key={i} opacity={op}
            onMouseEnter={() => { setHover(i); onHover?.(i); }}
            onMouseLeave={() => { setHover(null); onHover?.(null); }}
            style={{ cursor: onHover ? "pointer" : "default" }}>
            <title>{[c.label, c.value === null ? "sin dato (no es cero)" : `valor ${c.value}`, c.color ? `color ${c.color}` : null, c.kind ? KIND_LABEL[c.kind] : null].filter(Boolean).join(" · ")}</title>
            {c.band && <rect x={cx - spacing / 2 + 1} y={2} width={spacing - 2} height={5} rx={2} fill={c.band} opacity={0.9} />}
            {isActive && <rect x={cx - spacing / 2 + 2} y={TOP - 18} width={spacing - 4} height={cordEnd - TOP + 30} rx={8} fill="var(--tint-2)" />}
            <g className={animate ? "cord-sway" : undefined} style={{ animationDelay: `${(i % 7) * -0.8}s` }}>
              <line x1={cx} y1={TOP - 10} x2={cx} y2={cordEnd} stroke={cols[0]} strokeWidth={4.2} strokeLinecap="round"
                className={animate ? "cord-drop" : undefined} style={{ ["--len" as string]: len, animationDelay: `${i * 18}ms` }} />
              {cols.length > 1 && (
                <line x1={cx} y1={TOP - 10} x2={cx} y2={cordEnd} stroke={cols[1]} strokeWidth={4.2} strokeDasharray="5 5" />
              )}
              {c.value !== null && c.value > 0 && <Knots x={cx} value={c.value} color={knotColor(cols[0])} />}
              {c.value === null && (
                <text x={cx} y={(TOP + cordEnd) / 2} textAnchor="middle" fontSize={11} fill="var(--muted)" className="mono">∅</text>
              )}
              {(c.children ?? 0) > 0 && (
                <path d={`M${cx} ${TOP + 30} q 8 6 8 34`} stroke={cols[0]} strokeWidth={2} fill="none" opacity={0.7} />
              )}
            </g>
            {showKinds && c.kind && (
              <circle cx={cx} cy={cordEnd + 12} r={5.5} fill={KIND_COLOR[c.kind]} stroke="var(--bg)" strokeWidth={1.5} />
            )}
            {c.tag && (
              <text x={cx} y={height - 8} textAnchor="middle" fontSize={8.5} fill="var(--faint)" className="mono">{c.tag}</text>
            )}
          </g>
        );
      })}
    </svg>
  );
}

function knotColor(hex: string) {
  // contraste: nudos oscuros sobre cuerdas claras y claros sobre cuerdas oscuras
  if (!hex.startsWith("#") || hex.length !== 7) return "#2a1a10";
  const n = parseInt(hex.slice(1), 16);
  const l = 0.299 * ((n >> 16) & 255) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255);
  return l > 140 ? "#3a2414" : "#f1e2c4";
}

export function shade(hex: string) {
  // nudos un poco más oscuros que la cuerda
  if (!hex.startsWith("#") || hex.length !== 7) return "#3b2a1c";
  const n = parseInt(hex.slice(1), 16);
  const r = Math.max(0, ((n >> 16) & 255) - 60), g = Math.max(0, ((n >> 8) & 255) - 60), b = Math.max(0, (n & 255) - 60);
  return `rgb(${r},${g},${b})`;
}

export function KindLegend() {
  return (
    <div className="flex flex-wrap gap-3 text-xs text-muted">
      {Object.entries(KIND_LABEL).map(([k, l]) => (
        <span key={k} className="inline-flex items-center gap-1.5">
          <span className="inline-block h-2.5 w-2.5 rounded-full" style={{ background: KIND_COLOR[k] }} /> {l}
        </span>
      ))}
      <span className="inline-flex items-center gap-1.5"><span className="mono">∅</span> vacío ≠ cero</span>
    </div>
  );
}
