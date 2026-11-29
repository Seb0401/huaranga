"use client";

import { useEffect, useRef, useState } from "react";

export function Stat({ label, value, hint, tone, icon }: { label: string; value: React.ReactNode; hint?: React.ReactNode; tone?: string; icon?: React.ReactNode }) {
  return (
    <div className="panel-flat glow-card p-4" style={{ ["--tone" as string]: tone ?? "var(--ocre)" }}>
      <div className="flex items-start justify-between gap-2">
        <div className="text-[11px] uppercase tracking-wider text-muted">{label}</div>
        {icon && <span className="icon-badge !h-8 !w-8">{icon}</span>}
      </div>
      <div className="display mt-1 text-3xl font-semibold" style={{ color: tone }}>{value}</div>
      {hint && <div className="mt-1 text-xs text-faint">{hint}</div>}
    </div>
  );
}

/** Número que cuenta hasta su valor al aparecer. */
export function CountUp({ to, decimals = 0, ms = 900 }: { to: number; decimals?: number; ms?: number }) {
  const [v, setV] = useState(0);
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    let raf = 0;
    const start = performance.now();
    const tick = (t: number) => {
      const k = Math.min(1, (t - start) / ms);
      setV(to * (1 - Math.pow(1 - k, 3)));
      if (k < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [to, ms]);
  return <span ref={ref} className="mono">{v.toLocaleString("es-PE", { maximumFractionDigits: decimals, minimumFractionDigits: decimals })}</span>;
}

/** Histograma superpuesto de dos distribuciones nulas con la línea del valor observado. */
export function NullHistogram({ n1, n2, observed, pN1, pN2, height = 220 }: {
  n1: number[]; n2: number[]; observed: number; pN1: number; pN2: number; height?: number;
}) {
  const W = 640, H = height, pad = { l: 36, r: 14, t: 50, b: 34 };
  const all = [...n1, ...n2, observed];
  const lo = Math.min(...all), hi = Math.max(...all) * 1.04 + 1e-9;
  const bins = 32;
  const bw = (hi - lo) / bins || 1;
  const count = (arr: number[]) => {
    const c = new Array(bins).fill(0);
    arr.forEach((v) => { c[Math.min(bins - 1, Math.max(0, Math.floor((v - lo) / bw)))]++; });
    return c;
  };
  const c1 = count(n1), c2 = count(n2);
  const maxC = Math.max(1, ...c1, ...c2);
  const sx = (v: number) => pad.l + ((v - lo) / (hi - lo)) * (W - pad.l - pad.r);
  const sy = (c: number) => H - pad.b - (c / maxC) * (H - pad.t - pad.b);
  const barW = (W - pad.l - pad.r) / bins;
  const ox = sx(observed);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Distribución de puntajes bajo los modelos nulos">
      <line x1={pad.l} y1={H - pad.b} x2={W - pad.r} y2={H - pad.b} stroke="var(--border-strong)" />
      {c1.map((c, i) => c > 0 && (
        <rect key={`a${i}`} x={pad.l + i * barW + 1} y={sy(c)} width={barW - 2} height={H - pad.b - sy(c)} fill="var(--muted)" opacity={0.55} rx={2} />
      ))}
      {c2.map((c, i) => c > 0 && (
        <rect key={`b${i}`} x={pad.l + i * barW + 1} y={sy(c)} width={barW - 2} height={H - pad.b - sy(c)} fill="var(--ocre)" opacity={0.55} rx={2} />
      ))}
      <line x1={ox} x2={ox} y1={pad.t - 6} y2={H - pad.b} stroke="var(--jade)" strokeWidth={3} />
      <text x={Math.min(ox + 6, W - 120)} y={pad.t - 10} fontSize={12} fill="var(--jade)" fontWeight={700}>
        observado {observed.toFixed(1)}
      </text>
      {[lo, (lo + hi) / 2, hi].map((t, i) => (
        <text key={i} x={sx(t)} y={H - pad.b + 16} fontSize={10} fill="var(--faint)" textAnchor="middle" className="mono">{t.toFixed(0)}</text>
      ))}
      <text x={W / 2} y={H - 4} fontSize={10.5} fill="var(--muted)" textAnchor="middle">puntaje de alineamiento</text>
      <g fontSize={11} transform={`translate(${pad.l + 6}, 6)`}>
        <rect width={10} height={10} fill="var(--muted)" opacity={0.6} rx={2} />
        <text x={14} y={9} fill="var(--fg)">N1 · valores barajados (p = {pN1.toFixed(4)})</text>
        <rect y={16} width={10} height={10} fill="var(--ocre)" opacity={0.7} rx={2} />
        <text x={14} y={25} fill="var(--fg)">N2 · modelos señuelo (p = {pN2.toFixed(4)})</text>
      </g>
    </svg>
  );
}

export function Verdict({ pN1, pN2, alpha = 0.05 }: { pN1: number; pN2: number; alpha?: number }) {
  const a = pN1 <= alpha, b = pN2 <= alpha;
  const [tone, title, text] = a && b
    ? ["var(--jade)", "Pasa N1 y N2", "El orden de los valores no es casual y el orden de Huánuco encaja mejor que órdenes alternativos."]
    : a ? ["var(--indigo)", "Pasa N1, falla N2", "Es un registro decimal estructurado, pero no específico del orden de Huánuco."]
      : ["var(--faint)", "No se distingue del azar", "El parecido aparece también con los valores barajados."];
  return (
    <div className="panel-flat flex items-start gap-3 p-4" style={{ borderColor: tone }}>
      <span className="mt-1 inline-block h-3 w-3 shrink-0 rounded-full" style={{ background: tone }} />
      <div>
        <div className="font-semibold" style={{ color: tone }}>{title}</div>
        <div className="text-sm text-muted">{text} (α = {alpha}, nominal)</div>
      </div>
    </div>
  );
}

export function Spinner({ label = "El motor está calculando…" }: { label?: string }) {
  return (
    <div className="flex items-center gap-3 text-sm text-muted">
      <span className="flex gap-1">
        {[0, 1, 2].map((i) => <span key={i} className="pulse inline-block h-2 w-2 rounded-full bg-ocre" style={{ animationDelay: `${i * 0.2}s` }} />)}
      </span>
      {label}
    </div>
  );
}

export function ErrorBox({ error }: { error: string }) {
  return (
    <div className="panel-flat p-4 text-sm" style={{ borderColor: "var(--cochinilla)" }}>
      <strong style={{ color: "var(--cochinilla)" }}>No se pudo consultar el motor.</strong> {error}
      <div className="mt-1 text-faint">El primer uso descarga el corpus público (≈8 MB) y puede tardar unos segundos; vuelve a intentarlo.</div>
    </div>
  );
}

export function Slider({ label, value, min, max, step, onChange, hint }: {
  label: string; value: number; min: number; max: number; step: number; onChange: (v: number) => void; hint?: string;
}) {
  return (
    <label className="block">
      <div className="flex items-baseline justify-between text-sm">
        <span>{label}</span>
        <span className="mono text-ocre">{value}</span>
      </div>
      <input type="range" min={min} max={max} step={step} value={value} onChange={(e) => onChange(parseFloat(e.target.value))} />
      {hint && <div className="text-xs text-faint">{hint}</div>}
    </label>
  );
}

export function SectionTitle({ kicker, title, children, icon }: { kicker: string; title: React.ReactNode; children?: React.ReactNode; icon?: React.ReactNode }) {
  return (
    <header className="mb-6 rise">
      <div className="flex items-center gap-2">{icon && <span className="icon-badge !h-7 !w-7">{icon}</span>}<span className="kicker">{kicker}</span></div>
      <h1 className="display mt-2 text-3xl font-semibold sm:text-4xl">{title}</h1>
      {children && <p className="mt-3 max-w-3xl text-muted">{children}</p>}
    </header>
  );
}
