"use client";

import { useState } from "react";
import { KIND_COLOR, KIND_LABEL, BLOCK_COLOR } from "@/lib/colors";

/* ---------------------------------------------------------------- tooltip helper */
function useTip() {
  const [tip, setTip] = useState<{ x: number; y: number; html: React.ReactNode } | null>(null);
  const node = tip ? <div className="tip" style={{ left: tip.x, top: tip.y }}>{tip.html}</div> : null;
  return { setTip, node };
}

/* ---------------------------------------------------------------- donut */
export function Donut({ data, size = 170, center, sub }: {
  data: { label: string; value: number; color: string }[]; size?: number; center?: React.ReactNode; sub?: string;
}) {
  const { setTip, node } = useTip();
  const total = data.reduce((a, d) => a + d.value, 0) || 1;
  const r = size / 2 - 12, c = 2 * Math.PI * r;
  let acc = 0;
  return (
    <div className="flex flex-wrap items-center gap-5">
      <div className="relative" style={{ width: size, height: size }}>
        <svg viewBox={`0 0 ${size} ${size}`} width={size} height={size} role="img" aria-label="Gráfico de anillo">
          <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--ch-grid)" strokeWidth={16} />
          {data.map((d) => {
            const len = (d.value / total) * c;
            const gap = data.length > 1 ? Math.min(3, len) : 0;
            const el = (
              <circle key={d.label} cx={size / 2} cy={size / 2} r={r} fill="none" stroke={d.color} strokeWidth={16}
                strokeDasharray={`${Math.max(0, len - gap)} ${c}`} strokeDashoffset={-acc} transform={`rotate(-90 ${size / 2} ${size / 2})`}
                style={{ transition: "stroke-dasharray .6s" }}
                onMouseMove={(e) => { const b = (e.currentTarget.ownerSVGElement!.parentElement as HTMLElement).getBoundingClientRect(); setTip({ x: e.clientX - b.left, y: e.clientY - b.top, html: <><strong>{d.label}</strong> · {d.value} ({((d.value / total) * 100).toFixed(1)} %)</> }); }}
                onMouseLeave={() => setTip(null)} />
            );
            acc += len;
            return el;
          })}
        </svg>
        <div className="pointer-events-none absolute inset-0 grid place-items-center text-center">
          <div><div className="display text-3xl font-semibold">{center ?? total}</div>{sub && <div className="text-[11px] text-muted">{sub}</div>}</div>
        </div>
        {node}
      </div>
      <ul className="space-y-1.5 text-sm">
        {data.map((d) => (
          <li key={d.label} className="flex items-center gap-2">
            <span className="inline-block h-2.5 w-2.5 rounded-full" style={{ background: d.color }} />
            <span className="text-muted">{d.label}</span>
            <span className="mono ml-auto pl-3">{d.value}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

/* ---------------------------------------------------------------- horizontal bar list */
export function BarList({ data, color = "var(--ch-indigo)", unit = "" }: {
  data: { label: string; value: number; hint?: string; icon?: React.ReactNode }[]; color?: string; unit?: string;
}) {
  const max = Math.max(1, ...data.map((d) => d.value));
  return (
    <ul className="space-y-2.5">
      {data.map((d, i) => (
        <li key={d.label} className="group" title={d.hint}>
          <div className="flex items-baseline justify-between gap-2 text-sm">
            <span className="flex items-center gap-1.5 truncate">{d.icon}{d.label}</span>
            <span className="mono text-xs text-muted">{d.value}{unit}</span>
          </div>
          <div className="mt-1 h-2 overflow-hidden rounded-full" style={{ background: "var(--ch-grid)" }}>
            <div className="grow h-full rounded-full" style={{ width: `${(d.value / max) * 100}%`, background: color, animationDelay: `${i * 60}ms` }} />
          </div>
        </li>
      ))}
    </ul>
  );
}

/* ---------------------------------------------------------------- radial gauge */
export function Gauge({ value, label, size = 132, color = "var(--ch-approx)" }: { value: number; label?: string; size?: number; color?: string }) {
  const r = size / 2 - 10, c = Math.PI * r;
  const v = Math.max(0, Math.min(1, value));
  return (
    <svg viewBox={`0 0 ${size} ${size / 2 + 18}`} width={size} role="img" aria-label={`Puntaje ${value.toFixed(3)}`}>
      <path d={`M10 ${size / 2} A ${r} ${r} 0 0 1 ${size - 10} ${size / 2}`} fill="none" stroke="var(--ch-grid)" strokeWidth={12} strokeLinecap="round" />
      <path d={`M10 ${size / 2} A ${r} ${r} 0 0 1 ${size - 10} ${size / 2}`} fill="none" stroke={color} strokeWidth={12} strokeLinecap="round"
        strokeDasharray={`${v * c} ${c}`} style={{ transition: "stroke-dasharray .6s var(--ease)" }} />
      <text x={size / 2} y={size / 2 - 4} textAnchor="middle" fontSize={24} fontWeight={700} fill="var(--fg)" className="mono">{value.toFixed(3)}</text>
      {label && <text x={size / 2} y={size / 2 + 14} textAnchor="middle" fontSize={10} fill="var(--muted)">{label}</text>}
    </svg>
  );
}

/* ---------------------------------------------------------------- stacked bar by match kind */
export function KindBar({ counts, total }: { counts: Record<string, number>; total: number }) {
  const order = ["exact", "approx", "mismatch", "missing"];
  const unmatched = Math.max(0, total - order.reduce((a, k) => a + (counts[k] ?? 0), 0));
  return (
    <div>
      <div className="flex h-3.5 gap-[2px] overflow-hidden rounded-full">
        {order.map((k) => (counts[k] ?? 0) > 0 && (
          <div key={k} className="grow h-full" style={{ flex: counts[k], background: KIND_COLOR[k] }} title={`${KIND_LABEL[k]}: ${counts[k]}`} />
        ))}
        {unmatched > 0 && <div className="h-full" style={{ flex: unmatched, background: "var(--ch-grid)" }} title={`Sin emparejar: ${unmatched}`} />}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-xs text-muted">
        {order.map((k) => <span key={k} className="inline-flex items-center gap-1"><span className="h-2 w-2 rounded-full" style={{ background: KIND_COLOR[k] }} />{KIND_LABEL[k]} <span className="mono text-fg">{counts[k] ?? 0}</span></span>)}
        <span className="inline-flex items-center gap-1"><span className="h-2 w-2 rounded-full" style={{ background: "var(--ch-grid)", outline: "1px solid var(--border-strong)" }} />Sin emparejar <span className="mono text-fg">{unmatched}</span></span>
      </div>
    </div>
  );
}

/* ---------------------------------------------------------------- p-value meter (log scale) */
export function PMeter({ label, p, alpha }: { label: string; p: number | null; alpha: number }) {
  const lo = Math.log10(0.0001), hi = 0;
  const pos = (v: number) => ((Math.log10(Math.max(v, 0.0001)) - lo) / (hi - lo)) * 100;
  const pass = p !== null && p <= alpha;
  return (
    <div>
      <div className="flex items-baseline justify-between text-[11px]">
        <span className="text-muted">{label}</span>
        <span className="mono" style={{ color: pass ? "var(--ch-exact)" : "var(--muted)" }}>{p?.toFixed(4) ?? "—"} {pass ? "✓" : ""}</span>
      </div>
      <div className="relative mt-1 h-1.5 rounded-full" style={{ background: "linear-gradient(90deg, color-mix(in oklab, var(--ch-exact) 55%, transparent), var(--ch-grid) 70%)" }}>
        <div className="absolute top-[-3px] h-[12px] w-px" style={{ left: `${pos(alpha)}%`, background: "var(--fg)", opacity: 0.5 }} title={`α = ${alpha}`} />
        {p !== null && <div className="absolute top-1/2 h-3 w-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-2" style={{ left: `${pos(p)}%`, background: pass ? "var(--ch-exact)" : "var(--muted)", borderColor: "var(--surface)" }} />}
      </div>
    </div>
  );
}

/* ---------------------------------------------------------------- Telar de evidencia */
export type TelarRow = { key: string; alias: string | null; rank?: number; tier?: number; norm: number; scale?: string; kinds: (string | null)[] };

/**
 * Cada fila es un quipu candidato; cada columna, una cuerda del modelo de Huánuco.
 * El color dice cómo se reprodujo esa cuerda. Se lee como un tejido: cuanto más denso el verde, más fiel la copia.
 */
export function Telar({ rows, model, onPick, highlight }: {
  rows: TelarRow[]; model: { service: string; block: string; value: number }[]; onPick?: (key: string) => void; highlight?: string[];
}) {
  const { setTip, node } = useTip();
  const cell = 22, gap = 2, labelW = 150, top = 30;
  const xs: number[] = [];
  let x = labelW;
  model.forEach((m, i) => { if (i > 0 && model[i - 1].block !== m.block) x += 8; xs.push(x); x += cell + gap; });
  const W = x + 70, H = top + rows.length * (cell + gap) + 8;
  return (
    <div className="relative overflow-x-auto">
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", minWidth: 640, height: "auto" }} role="img" aria-label="Telar de evidencia: coincidencia de cada candidato con cada cuerda del modelo">
        {model.map((m, i) => (
          <g key={i}>
            <rect x={xs[i]} y={4} width={cell} height={5} rx={2} fill={BLOCK_COLOR[m.block]} opacity={0.85} />
            <text x={xs[i] + cell / 2} y={24} textAnchor="middle" fontSize={9} fill="var(--faint)" className="mono">{m.value}</text>
          </g>
        ))}
        {rows.map((r, ri) => {
          const y = top + ri * (cell + gap);
          const hl = highlight?.includes(r.key);
          return (
            <g key={r.key} style={{ cursor: onPick ? "pointer" : "default" }} onClick={() => onPick?.(r.key)}>
              {hl && <rect x={0} y={y - 1} width={W} height={cell + 2} rx={6} fill="var(--tint)" />}
              <text x={6} y={y + cell / 2 + 4} fontSize={11} fill="var(--fg)" className="mono">{r.rank ?? ri + 1}. {r.key.split("/")[0]}</text>
              <text x={labelW - 8} y={y + cell / 2 + 4} fontSize={10} fill="var(--muted)" textAnchor="end">{(r.alias ?? "").split(";").pop()}</text>
              {r.kinds.map((k, i) => (
                <rect key={i} x={xs[i]} y={y} width={cell} height={cell} rx={k ? 4 : 3}
                  fill={k ? KIND_COLOR[k] : "var(--ch-na)"} opacity={k ? 1 : 0.35}
                  onMouseMove={(e) => { const b = (e.currentTarget.ownerSVGElement!.parentElement as HTMLElement).getBoundingClientRect(); setTip({ x: e.clientX - b.left, y: e.clientY - b.top, html: <><strong>{r.key}</strong> · {model[i].service} ({model[i].value}) → {k ? KIND_LABEL[k] : "sin emparejar"}</> }); }}
                  onMouseLeave={() => setTip(null)} />
              ))}
              {/* barra de puntaje al final de la fila */}
              <rect x={x + 6} y={y + 6} width={50} height={cell - 12} rx={4} fill="var(--ch-grid)" />
              <rect x={x + 6} y={y + 6} width={50 * Math.max(0, Math.min(1, r.norm))} height={cell - 12} rx={4} fill="var(--ch-approx)" />
            </g>
          );
        })}
      </svg>
      {node}
    </div>
  );
}

export function TelarLegend() {
  return (
    <div className="flex flex-wrap gap-3 text-xs text-muted">
      {["exact", "approx", "mismatch", "missing"].map((k) => (
        <span key={k} className="inline-flex items-center gap-1.5"><span className="inline-block h-3 w-3 rounded" style={{ background: KIND_COLOR[k] }} />{KIND_LABEL[k]}</span>
      ))}
      <span className="inline-flex items-center gap-1.5"><span className="inline-block h-3 w-3 rounded" style={{ background: "var(--ch-na)", opacity: 0.5 }} />Sin emparejar</span>
      <span className="inline-flex items-center gap-1.5"><span className="inline-block h-2 w-5 rounded" style={{ background: "var(--ch-approx)" }} />Puntaje</span>
    </div>
  );
}

/* ---------------------------------------------------------------- smoothed null distributions */
function density(xs: number[], lo: number, hi: number, n = 80) {
  if (!xs.length) return [];
  const mean = xs.reduce((a, b) => a + b, 0) / xs.length;
  const sd = Math.sqrt(xs.reduce((a, b) => a + (b - mean) ** 2, 0) / xs.length) || 1;
  const h = 1.06 * sd * Math.pow(xs.length, -0.2);
  const out: [number, number][] = [];
  for (let i = 0; i <= n; i++) {
    const x = lo + ((hi - lo) * i) / n;
    let s = 0;
    for (const v of xs) s += Math.exp(-0.5 * ((x - v) / h) ** 2);
    out.push([x, s / (xs.length * h * Math.sqrt(2 * Math.PI))]);
  }
  return out;
}

export function NullDensity({ n1, n2, observed, pN1, pN2, height = 240 }: {
  n1: number[]; n2: number[]; observed: number; pN1: number; pN2: number; height?: number;
}) {
  const W = 680, H = height, pad = { l: 16, r: 16, t: 56, b: 34 };
  const all = [...n1, ...n2, observed];
  const lo = Math.min(...all) - 2, hi = Math.max(...all) + 3;
  const d1 = density(n1, lo, hi), d2 = density(n2, lo, hi);
  const maxY = Math.max(...d1.map((d) => d[1]), ...d2.map((d) => d[1]), 1e-9);
  const sx = (v: number) => pad.l + ((v - lo) / (hi - lo)) * (W - pad.l - pad.r);
  const sy = (v: number) => H - pad.b - (v / maxY) * (H - pad.t - pad.b);
  const path = (d: [number, number][]) => `M${sx(d[0][0])} ${sy(0)} ` + d.map(([x, y]) => `L${sx(x)} ${sy(y)}`).join(" ") + ` L${sx(d[d.length - 1][0])} ${sy(0)} Z`;
  const tail = (d: [number, number][]) => {
    const t = d.filter(([x]) => x >= observed);
    if (t.length < 2) return "";
    return `M${sx(observed)} ${sy(0)} ` + t.map(([x, y]) => `L${sx(x)} ${sy(y)}`).join(" ") + ` L${sx(t[t.length - 1][0])} ${sy(0)} Z`;
  };
  const ox = sx(observed);
  const ticks = 5;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Distribuciones de los modelos nulos con el puntaje observado">
      <defs>
        <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="6" stroke="var(--ch-mismatch)" strokeWidth="2" />
        </pattern>
      </defs>
      {Array.from({ length: ticks + 1 }, (_, i) => lo + ((hi - lo) * i) / ticks).map((t, i) => (
        <g key={i}>
          <line x1={sx(t)} x2={sx(t)} y1={pad.t - 6} y2={H - pad.b} stroke="var(--ch-grid)" />
          <text x={sx(t)} y={H - pad.b + 16} fontSize={10} fill="var(--faint)" textAnchor="middle" className="mono">{t.toFixed(0)}</text>
        </g>
      ))}
      <path d={path(d1)} fill="var(--muted)" opacity={0.28} stroke="var(--muted)" strokeWidth={2} />
      <path d={path(d2)} fill="var(--ch-approx)" opacity={0.3} stroke="var(--ch-approx)" strokeWidth={2} />
      <path d={tail(d1)} fill="url(#hatch)" opacity={0.7} />
      <path d={tail(d2)} fill="url(#hatch)" opacity={0.7} />
      <line x1={pad.l} x2={W - pad.r} y1={H - pad.b} y2={H - pad.b} stroke="var(--border-strong)" />
      <line x1={ox} x2={ox} y1={pad.t - 10} y2={H - pad.b} stroke="var(--ch-exact)" strokeWidth={3} />
      <circle cx={ox} cy={pad.t - 10} r={5} fill="var(--ch-exact)" />
      <text x={ox > W - 170 ? ox - 8 : ox + 8} y={pad.t - 6} fontSize={12} fill="var(--fg)" fontWeight={700} textAnchor={ox > W - 170 ? "end" : "start"}>observado {observed.toFixed(1)}</text>
      <text x={W / 2} y={H - 4} fontSize={10.5} fill="var(--muted)" textAnchor="middle">puntaje de alineamiento · área rayada = réplicas que igualan o superan lo observado</text>
      <g fontSize={11.5} transform="translate(18, 10)">
        <rect width={12} height={12} rx={3} fill="var(--muted)" opacity={0.6} />
        <text x={18} y={10} fill="var(--fg)">N1 · valores barajados</text>
        <text x={190} y={10} fill="var(--fg)" className="mono" fontWeight={700}>p = {pN1.toFixed(4)}</text>
        <rect y={18} width={12} height={12} rx={3} fill="var(--ch-approx)" opacity={0.8} />
        <text x={18} y={28} fill="var(--fg)">N2 · modelos señuelo</text>
        <text x={190} y={28} fill="var(--fg)" className="mono" fontWeight={700}>p = {pN2.toFixed(4)}</text>
      </g>
    </svg>
  );
}

/* ---------------------------------------------------------------- funnel */
export function Funnel({ steps }: { steps: { n: number; label: string; hint: string; tone: string }[] }) {
  const max = steps[0].n;
  return (
    <div className="space-y-2.5">
      {steps.map((s, i) => {
        const w = Math.max(6, Math.sqrt(s.n / max) * 100);
        return (
          <div key={s.label} className="grid grid-cols-[1fr] items-center gap-3 md:grid-cols-[1fr_260px]">
            <div className="relative h-12">
              <div className="grow absolute inset-y-0 left-0 flex items-center rounded-xl px-4"
                style={{ width: `${w}%`, background: `linear-gradient(90deg, color-mix(in oklab, ${s.tone} 75%, transparent), color-mix(in oklab, ${s.tone} 35%, transparent))`, animationDelay: `${i * 90}ms` }}>
                <span className="display text-2xl font-semibold" style={{ color: "#fff8ee" }}>{s.n.toLocaleString("es-PE")}</span>
              </div>
            </div>
            <div><div className="font-semibold">{s.label}</div><div className="text-xs text-muted">{s.hint}</div></div>
          </div>
        );
      })}
      <p className="text-[11px] text-faint">Ancho proporcional a la raíz cuadrada del conteo, para que las etapas pequeñas sigan visibles.</p>
    </div>
  );
}

/* ---------------------------------------------------------------- mapa de evidencia (dispersión) */
export type MapPoint = { key: string; label: string; sub?: string; p1: number; p2: number; size: number; color: string; top?: boolean };

/**
 * Cada punto es un registro. Eje x: fuerza contra N1 (−log10 p, a la derecha = menos casual).
 * Eje y: fuerza contra N2 (arriba = más específico del orden de Huánuco). Cuadrante superior derecho = pasa ambos.
 */
export function EvidenceMap({ points, onPick, a1 = 0.01, a2 = 0.05, height = 380 }: {
  points: MapPoint[]; onPick?: (key: string) => void; a1?: number; a2?: number; height?: number;
}) {
  const [hover, setHover] = useState<MapPoint | null>(null);
  const W = 720, H = height, pad = { l: 52, r: 20, t: 20, b: 46 };
  const xMax = 4.2, yMax = 3;
  const lx = (p: number) => Math.min(xMax, -Math.log10(Math.max(p, 1e-5)));
  const sx = (p: number) => pad.l + (lx(p) / xMax) * (W - pad.l - pad.r);
  const sy = (p: number) => H - pad.b - (Math.min(yMax, -Math.log10(Math.max(p, 1e-5))) / yMax) * (H - pad.t - pad.b);
  const tx = sx(a1), ty = sy(a2);
  const sorted = [...points].sort((a, b) => Number(!!a.top) - Number(!!b.top));
  return (
    <div className="relative">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Mapa de evidencia: p N1 frente a p N2 por registro">
        {/* cuadrante ganador */}
        <rect x={tx} y={pad.t} width={W - pad.r - tx} height={ty - pad.t} fill="var(--ch-exact)" opacity={0.08} rx={8} />
        <rect x={tx} y={ty} width={W - pad.r - tx} height={H - pad.b - ty} fill="var(--ch-indigo)" opacity={0.06} />
        {[0, 1, 2, 3, 4].map((v) => (
          <g key={`x${v}`}>
            <line x1={pad.l + (v / xMax) * (W - pad.l - pad.r)} x2={pad.l + (v / xMax) * (W - pad.l - pad.r)} y1={pad.t} y2={H - pad.b} stroke="var(--ch-grid)" />
            <text x={pad.l + (v / xMax) * (W - pad.l - pad.r)} y={H - pad.b + 16} fontSize={10} textAnchor="middle" fill="var(--faint)" className="mono">{v === 0 ? "1" : `1e-${v}`}</text>
          </g>
        ))}
        {[0, 1, 2, 3].map((v) => (
          <g key={`y${v}`}>
            <line x1={pad.l} x2={W - pad.r} y1={H - pad.b - (v / yMax) * (H - pad.t - pad.b)} y2={H - pad.b - (v / yMax) * (H - pad.t - pad.b)} stroke="var(--ch-grid)" />
            <text x={pad.l - 8} y={H - pad.b - (v / yMax) * (H - pad.t - pad.b) + 3} fontSize={10} textAnchor="end" fill="var(--faint)" className="mono">{v === 0 ? "1" : `1e-${v}`}</text>
          </g>
        ))}
        <line x1={tx} x2={tx} y1={pad.t} y2={H - pad.b} stroke="var(--fg)" strokeDasharray="5 5" opacity={0.45} />
        <line x1={pad.l} x2={W - pad.r} y1={ty} y2={ty} stroke="var(--fg)" strokeDasharray="5 5" opacity={0.45} />
        <text x={W - pad.r - 8} y={pad.t + 16} fontSize={11.5} textAnchor="end" fill="var(--ch-exact)" fontWeight={700}>Orden de Huánuco · pasa N1 y N2</text>
        <text x={W - pad.r - 8} y={H - pad.b - 10} fontSize={11.5} textAnchor="end" fill="var(--ch-indigo)" fontWeight={700}>Decimal genérico · solo N1</text>
        <text x={pad.l + 8} y={H - pad.b - 10} fontSize={11} fill="var(--faint)">Compatible con el azar</text>
        <text x={tx + 4} y={H - pad.b + 30} fontSize={10} fill="var(--muted)">α N1 = {a1}</text>
        <text x={pad.l + 4} y={ty - 5} fontSize={10} fill="var(--muted)">α N2 = {a2}</text>
        <text x={(W + pad.l) / 2} y={H - 4} fontSize={11} textAnchor="middle" fill="var(--muted)">p N1 · valores del quipu barajados (→ menos casual)</text>
        <text transform={`translate(14 ${(H - pad.b + pad.t) / 2}) rotate(-90)`} fontSize={11} textAnchor="middle" fill="var(--muted)">p N2 · señuelos (↑ más específico)</text>
        {sorted.map((p) => (
          <circle key={p.key} cx={+sx(p.p1).toFixed(2)} cy={+sy(p.p2).toFixed(2)} r={+p.size.toFixed(2)} fill={p.color} opacity={p.top ? 0.95 : p.color === "var(--muted)" ? 0.3 : 0.75}
            stroke={p.top ? "var(--fg)" : "var(--surface)"} strokeWidth={p.top ? 1.5 : 1}
            style={{ cursor: onPick ? "pointer" : "default", transition: "r .2s" }}
            onMouseEnter={() => setHover(p)} onMouseLeave={() => setHover(null)} onClick={() => onPick?.(p.key)} />
        ))}
        {points.filter((p) => p.top).map((p) => (
          <text key={`t${p.key}`} x={+(sx(p.p1) + p.size + 4).toFixed(2)} y={+(sy(p.p2) + 4).toFixed(2)} fontSize={11} fill="var(--fg)" fontWeight={600} pointerEvents="none">{p.label}</text>
        ))}
      </svg>
      {hover && (
        <div className="tip" style={{ left: `${(sx(hover.p1) / W) * 100}%`, top: `${(sy(hover.p2) / H) * 100}%` }}>
          <strong>{hover.label}</strong> {hover.sub && <span className="text-muted">· {hover.sub}</span>}
          <div className="mono">p N1 {hover.p1.toFixed(4)} · p N2 {hover.p2.toFixed(4)}</div>
        </div>
      )}
    </div>
  );
}
