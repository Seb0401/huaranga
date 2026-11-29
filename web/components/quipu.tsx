"use client";

import { useId, useState } from "react";
import { cordColors, KIND_COLOR, KIND_LABEL } from "@/lib/colors";

export type DrawCord = {
  value: number | null;
  color: string | null;
  label?: string;
  kind?: string; // exact | approx | mismatch | missing
  dim?: boolean;
  groupStart?: boolean;
  children?: number;
  tag?: string;
  band?: string;
};

const KNOT_ROWS = 4; // millares, centenas, decenas, unidades
const TOP = 34;
const ROW_GAP = 34;

function digits(v: number) {
  const out: number[] = [];
  let x = Math.abs(Math.round(v));
  for (let k = 0; k < 6; k++) { out.push(x % 10); x = Math.floor(x / 10); }
  return out;
}

function knotColor(hex: string) {
  if (!hex.startsWith("#") || hex.length !== 7) return "#2a1a10";
  const n = parseInt(hex.slice(1), 16);
  const l = 0.299 * ((n >> 16) & 255) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255);
  return l > 140 ? "#3a2414" : "#f1e2c4";
}

/** Nudos al estilo inca: nudos simples por potencia de 10 y nudo largo (con vueltas) en las unidades. */
function Knots({ x, value, color, uid }: { x: number; value: number; color: string; uid: string }) {
  const d = digits(value);
  const shapes: React.ReactNode[] = [];
  for (let k = KNOT_ROWS - 1; k >= 0; k--) {
    const n = d[k] + (k === KNOT_ROWS - 1 ? d.slice(KNOT_ROWS).reduce((a, b, i) => a + b * 10 ** (i + 1), 0) : 0);
    if (!n) continue;
    const yRow = TOP + 10 + (KNOT_ROWS - 1 - k) * ROW_GAP;
    if (k === 0) {
      const h = 6 + n * 2.6;
      shapes.push(
        <g key={k}>
          <rect x={x - 4} y={yRow} width={8} height={h} rx={4} fill={color} stroke="rgba(0,0,0,.4)" strokeWidth={0.7} />
          {Array.from({ length: n }, (_, t) => (
            <line key={t} x1={x - 3.4} x2={x + 3.4} y1={yRow + 3 + t * 2.6} y2={yRow + 4.4 + t * 2.6} stroke="rgba(0,0,0,.35)" strokeWidth={0.7} />
          ))}
        </g>,
      );
    } else {
      for (let i = 0; i < Math.min(n, 9); i++) {
        shapes.push(<circle key={`${k}-${i}`} cx={x} cy={yRow + i * 3.7} r={3.5} fill={`url(#knot-${uid}-${color === "#3a2414" ? "d" : "l"})`} stroke="rgba(0,0,0,.35)" strokeWidth={0.6} />);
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
  const uid = useId().replace(/[^a-zA-Z0-9]/g, "");
  const [hover, setHover] = useState<number | null>(null);
  const xs: number[] = [];
  let x = 26;
  cords.forEach((c, i) => { if (i > 0 && c.groupStart) x += spacing * 0.7; xs.push(x); x += spacing; });
  const width = x + 10;
  const cordEnd = height - (showKinds ? 46 : 24);
  const active = hover ?? selected ?? null;

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className={className} role="img" aria-label="Dibujo de cuerdas del quipu"
      style={{ width: "100%", minWidth: Math.round(width * 0.8), maxWidth: Math.round(width * 1.6), height: "auto", display: "block", margin: "0 auto" }}>
      <defs>
        <radialGradient id={`knot-${uid}-d`} cx=".35" cy=".35" r=".8"><stop offset="0" stopColor="#7a5236" /><stop offset="1" stopColor="#2a160a" /></radialGradient>
        <radialGradient id={`knot-${uid}-l`} cx=".35" cy=".35" r=".8"><stop offset="0" stopColor="#fffaf0" /><stop offset="1" stopColor="#cdb894" /></radialGradient>
        <filter id={`sh-${uid}`} filterUnits="userSpaceOnUse"><feDropShadow dx="1.2" dy="1.5" stdDeviation="1.2" floodOpacity=".35" /></filter>
      </defs>
      {/* cuerda principal torcida */}
      <path d={`M6 ${TOP - 12} Q ${width / 2} ${TOP - 2} ${width - 4} ${TOP - 12}`} stroke="var(--cord-primary)" strokeWidth={8} fill="none" strokeLinecap="round" filter={`url(#sh-${uid})`} />
      <path d={`M6 ${TOP - 12} Q ${width / 2} ${TOP - 2} ${width - 4} ${TOP - 12}`} stroke="rgba(0,0,0,.28)" strokeWidth={8} strokeDasharray="2 4" fill="none" />
      {cords.map((c, i) => {
        const cx = xs[i];
        const cols = cordColors(c.color);
        const len = cordEnd - TOP + 10;
        const isActive = active === i;
        return (
          <g key={i} opacity={c.dim ? 0.3 : 1}
            onMouseEnter={() => { setHover(i); onHover?.(i); }}
            onMouseLeave={() => { setHover(null); onHover?.(null); }}
            style={{ cursor: onHover ? "pointer" : "default", transition: "opacity .3s" }}>
            <title>{[c.label, c.value === null ? "sin dato (no es cero)" : `valor ${c.value}`, c.color ? `color ${c.color}` : null, c.kind ? KIND_LABEL[c.kind] : null].filter(Boolean).join(" · ")}</title>
            {c.band && <rect x={cx - spacing / 2 + 1} y={2} width={spacing - 2} height={5} rx={2} fill={c.band} opacity={0.9} />}
            {isActive && <rect x={cx - spacing / 2 + 2} y={TOP - 18} width={spacing - 4} height={cordEnd - TOP + 30} rx={8} fill="var(--tint-2)" stroke="var(--border-strong)" />}
            <g className={animate ? "cord-sway" : undefined} style={{ animationDelay: `${(i % 7) * -0.8}s` }} filter={`url(#sh-${uid})`}>
              <line x1={cx} y1={TOP - 10} x2={cx} y2={cordEnd} stroke={cols[0]} strokeWidth={4.6} strokeLinecap="round"
                className={animate ? "cord-drop" : undefined} style={{ ["--len" as string]: len, animationDelay: `${i * 18}ms` }} />
              {cols.length > 1 && <line x1={cx} y1={TOP - 10} x2={cx} y2={cordEnd} stroke={cols[1]} strokeWidth={4.6} strokeDasharray="4 4" />}
              {/* torsión del hilo */}
              <line x1={cx} y1={TOP - 10} x2={cx} y2={cordEnd} stroke="rgba(0,0,0,.22)" strokeWidth={4.6} strokeDasharray="1.2 2.8" />
              {/* borla */}
              <path d={`M${cx} ${cordEnd} l-2.5 7 M${cx} ${cordEnd} l0 8 M${cx} ${cordEnd} l2.5 7`} stroke={cols[0]} strokeWidth={1.2} strokeLinecap="round" />
              {c.value !== null && c.value > 0 && <Knots x={cx} value={c.value} color={knotColor(cols[0])} uid={uid} />}
              {c.value === null && <text x={cx} y={(TOP + cordEnd) / 2} textAnchor="middle" fontSize={12} fill="var(--muted)" className="mono">∅</text>}
              {(c.children ?? 0) > 0 && <path d={`M${cx} ${TOP + 30} q 9 6 9 36`} stroke={cols[0]} strokeWidth={2.2} fill="none" opacity={0.8} />}
            </g>
            {showKinds && c.kind && (
              <g>
                <circle cx={cx} cy={cordEnd + 18} r={6.5} fill={KIND_COLOR[c.kind]} stroke="var(--surface)" strokeWidth={2} />
                {c.kind === "exact" && <path d={`M${cx - 3} ${cordEnd + 18} l2 2 l4 -4`} stroke="#fff" strokeWidth={1.6} fill="none" />}
                {c.kind === "mismatch" && <path d={`M${cx - 2.5} ${cordEnd + 15.5} l5 5 M${cx + 2.5} ${cordEnd + 15.5} l-5 5`} stroke="#fff" strokeWidth={1.5} />}
                {c.kind === "approx" && <text x={cx} y={cordEnd + 21.5} textAnchor="middle" fontSize={9} fill="#fff" fontWeight={700}>≈</text>}
              </g>
            )}
            {c.tag && <text x={cx} y={height - 6} textAnchor="middle" fontSize={8.5} fill={isActive ? "var(--fg)" : "var(--faint)"} className="mono">{c.tag}</text>}
          </g>
        );
      })}
    </svg>
  );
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

/* ------------------------------------------------------------------------------------------
   Cinta de alineamiento: el modelo arriba, el registro abajo y un hilo de color que une cada
   cuerda del modelo con la cuerda del corpus con la que se emparejó (como un alineamiento de ADN).
   ------------------------------------------------------------------------------------------ */
type RibbonModel = { service: string; block: string; value: number; color: string };
type RibbonPend = { j: number; order: number | null; value: number | null; color: string | null; group: number | null; children: number };
type RibbonMatch = { i: number; j: number; kind: string; service: string; model_value: number; corpus_value: number | null; scaled_value: number | null; pair: boolean };

export function AlignmentRibbon({ model, pendants, matches, blockColor }: {
  model: RibbonModel[]; pendants: RibbonPend[]; matches: RibbonMatch[]; blockColor: Record<string, string>;
}) {
  const uid = useId().replace(/[^a-zA-Z0-9]/g, "");
  const [hover, setHover] = useState<number | null>(null); // índice de match
  const W = Math.max(760, Math.max(model.length, pendants.length) * 26 + 60);
  const rowH = 150, gapH = 120;
  const place = (n: number, groups: boolean[]) => {
    const extra = groups.filter(Boolean).length * 10;
    const step = (W - 60 - extra) / Math.max(1, n - 1 || 1);
    const xs: number[] = []; let x = 30;
    for (let i = 0; i < n; i++) { if (i > 0 && groups[i]) x += 10; xs.push(x); x += step; }
    return xs;
  };
  const mx = place(model.length, model.map((m, i) => i > 0 && model[i - 1].block !== m.block));
  const px = place(pendants.length, pendants.map((p, k) => k > 0 && p.group !== null && pendants[k - 1].group !== null && p.group !== pendants[k - 1].group));
  const pIndex = new Map(pendants.map((p, k) => [p.j, k]));
  const matchByI = new Map(matches.map((m, k) => [m.i, k]));
  const matchByJ = new Map(matches.map((m, k) => [m.j, k]));
  const yM0 = 46, yM1 = yM0 + rowH, yP0 = yM1 + gapH, yP1 = yP0 + rowH;
  const H = yP1 + 30;
  const hm = hover !== null ? matches[hover] : null;

  const cordG = (x: number, y0: number, y1: number, color: string | null, value: number | null, dim: boolean, key: string, onEnter?: () => void, tag?: string) => {
    const cols = cordColors(color);
    const d = value !== null ? digits(value) : null;
    return (
      <g key={key} opacity={dim ? 0.28 : 1} onMouseEnter={onEnter} onMouseLeave={() => setHover(null)} style={{ cursor: onEnter ? "pointer" : "default", transition: "opacity .25s" }}>
        <line x1={x} x2={x} y1={y0} y2={y1} stroke={cols[0]} strokeWidth={4.4} strokeLinecap="round" />
        {cols.length > 1 && <line x1={x} x2={x} y1={y0} y2={y1} stroke={cols[1]} strokeWidth={4.4} strokeDasharray="4 4" />}
        <line x1={x} x2={x} y1={y0} y2={y1} stroke="rgba(0,0,0,.22)" strokeWidth={4.4} strokeDasharray="1.2 2.8" />
        {d && [2, 1, 0].map((k) => d[k] > 0 && (
          k === 0
            ? <rect key={k} x={x - 3.6} y={y0 + 22 + 2 * 34} width={7.2} height={5 + d[0] * 2.2} rx={3.6} fill={knotColor(cols[0])} />
            : Array.from({ length: d[k] }, (_, t) => <circle key={`${k}${t}`} cx={x} cy={y0 + 22 + (2 - k) * 34 + t * 3.4} r={3.1} fill={knotColor(cols[0])} />)
        ))}
        {value === null && <text x={x} y={(y0 + y1) / 2} textAnchor="middle" fontSize={12} fill="var(--muted)">∅</text>}
        {tag && <text x={x} y={y1 + 14} textAnchor="middle" fontSize={8.5} fill="var(--faint)" className="mono">{tag}</text>}
      </g>
    );
  };

  return (
    <div className="relative">
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", minWidth: 680, height: "auto" }} role="img" aria-label="Alineamiento entre el modelo de Huánuco y el registro">
        <defs>
          <filter id={`rs-${uid}`} filterUnits="userSpaceOnUse"><feDropShadow dx="1" dy="1.4" stdDeviation="1" floodOpacity=".35" /></filter>
        </defs>
        <text x={14} y={13} fontSize={11} fill="var(--muted)" fontWeight={600} letterSpacing="1">MODELO DE HUÁNUCO</text>
        <text x={14} y={yP0 - 16} fontSize={11} fill="var(--muted)" fontWeight={600} letterSpacing="1">REGISTRO DEL CORPUS</text>
        {/* hilos de alineamiento */}
        {matches.map((m, k) => {
          const pk = pIndex.get(m.j);
          if (pk === undefined) return null;
          const x0 = mx[m.i], x1 = px[pk];
          const on = hover === null || hover === k;
          return (
            <path key={k} d={`M${x0} ${yM1 + 18} C ${x0} ${yM1 + 70}, ${x1} ${yP0 - 70}, ${x1} ${yP0 - 6}`}
              stroke={KIND_COLOR[m.kind]} strokeWidth={hover === k ? 4 : 2.2} fill="none" opacity={on ? 0.85 : 0.12}
              strokeDasharray={m.kind === "missing" ? "3 4" : undefined} onMouseEnter={() => setHover(k)} onMouseLeave={() => setHover(null)}
              style={{ transition: "opacity .2s" }} />
          );
        })}
        {/* modelo */}
        <path d={`M14 ${yM0 - 6} L${W - 14} ${yM0 - 6}`} stroke="var(--cord-primary)" strokeWidth={7} strokeLinecap="round" />
        {model.map((m, i) => (
          <g key={`b${i}`}><rect x={mx[i] - 9} y={yM0 - 24} width={18} height={4} rx={2} fill={blockColor[m.block]} /></g>
        ))}
        {model.map((m, i) => {
          const k = matchByI.get(i);
          return cordG(mx[i], yM0 - 4, yM1, m.color, m.value, k === undefined || (hover !== null && hover !== k), `m${i}`, k !== undefined ? () => setHover(k) : undefined, String(i + 1));
        })}
        {/* registro */}
        <path d={`M14 ${yP0 - 6} L${W - 14} ${yP0 - 6}`} stroke="var(--cord-primary)" strokeWidth={7} strokeLinecap="round" />
        {pendants.map((p, k) => {
          const mk = matchByJ.get(p.j);
          return cordG(px[k], yP0 - 4, yP1, p.color, p.value, mk === undefined || (hover !== null && hover !== mk), `p${k}`, mk !== undefined ? () => setHover(mk) : undefined, `#${p.order ?? p.j + 1}`);
        })}
      </svg>
      <div className="mt-2 min-h-[2.4rem] rounded-xl px-3 py-2 text-sm" style={{ background: "var(--inset)" }}>
        {hm ? (
          <span className="flex flex-wrap items-center gap-x-2">
            <span className="inline-block h-2.5 w-2.5 rounded-full" style={{ background: KIND_COLOR[hm.kind] }} />
            <strong>{hm.service}</strong> <span className="mono text-ocre">{hm.model_value}</span> ↔
            cuerda <span className="mono">#{pendants[pIndex.get(hm.j) ?? 0]?.order}</span> = <span className="mono">{hm.corpus_value ?? "∅"}</span>
            {hm.scaled_value !== null && <>(escalado <span className="mono">{hm.scaled_value}</span>)</>}
            <span style={{ color: KIND_COLOR[hm.kind] }}>· {KIND_LABEL[hm.kind]}</span>
            {hm.pair && <span className="chip">par igual</span>}
          </span>
        ) : <span className="text-faint">Pasa el cursor por un hilo o una cuerda para ver el emparejamiento.</span>}
      </div>
    </div>
  );
}
