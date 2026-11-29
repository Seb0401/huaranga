"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { EVALUATED, ROWS, STATS, TIER_COLOR, TIER_LABEL, META } from "@/lib/data";
import { SectionTitle, Stat } from "@/components/ui";
import { Donut } from "@/components/charts";
import { Collapsible } from "@/components/collapsible";
import { HelpCircle } from "lucide-react";
import { Activity, Binary, BarChart3, Filter, Layers, ListOrdered, MapPin, Search, Target } from "lucide-react";

function PDot({ p, alpha }: { p: number | null; alpha: number }) {
  if (p === null) return <span className="text-faint">—</span>;
  const pass = p <= alpha;
  const w = Math.max(4, (1 - Math.min(1, -Math.log10(Math.max(p, 1e-4)) / 4)) * 100);
  return (
    <span className="flex items-center gap-2">
      <span className="relative inline-block h-1.5 w-12 rounded-full" style={{ background: "var(--ch-grid)" }}>
        <span className="absolute inset-y-0 left-0 rounded-full" style={{ width: `${100 - w + 4}%`, background: pass ? "var(--ch-exact)" : "var(--muted)" }} />
      </span>
      <span className="mono text-xs" style={{ color: pass ? "var(--ch-exact)" : undefined }}>{p.toFixed(4)}</span>
    </span>
  );
}

function PHistogram({ ps }: { ps: number[] }) {
  const bins = 20, W = 560, H = 170, pad = 26;
  const c = new Array(bins).fill(0);
  ps.forEach((p) => { c[Math.min(bins - 1, Math.floor(p * bins))]++; });
  const max = Math.max(...c, 1);
  const exp = ps.length / bins;
  const bw = (W - pad * 2) / bins;
  const y = (v: number) => H - pad - (v / max) * (H - pad * 2);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Histograma de valores p N1">
      {c.map((v, i) => (
        <rect key={i} x={pad + i * bw + 1} y={y(v)} width={bw - 2} height={H - pad - y(v)} rx={2}
          fill={i === 0 ? "var(--ch-mismatch)" : "var(--ch-indigo)"} opacity={i === 0 ? 0.95 : 0.55} />
      ))}
      <line x1={pad} x2={W - pad} y1={y(exp)} y2={y(exp)} stroke="var(--fg)" strokeDasharray="5 5" opacity={0.6} />
      <text x={W - pad} y={y(exp) - 6} textAnchor="end" fontSize={11} fill="var(--muted)">esperado si todo fuera azar</text>
      <text x={pad} y={H - 6} fontSize={10} fill="var(--faint)" className="mono">0</text>
      <text x={W - pad} y={H - 6} fontSize={10} fill="var(--faint)" textAnchor="end" className="mono">1</text>
      <text x={W / 2} y={H - 6} fontSize={10.5} fill="var(--muted)" textAnchor="middle">p N1</text>
    </svg>
  );
}

export default function Ranking() {
  const [q, setQ] = useState("");
  const [tier, setTier] = useState<number | 0>(0);
  const [onlyEval, setOnlyEval] = useState(true);
  const [pMax, setPMax] = useState(1);
  const rows = useMemo(() => {
    const s = q.trim().toLowerCase();
    return (onlyEval ? EVALUATED : ROWS).filter((r) =>
      (!tier || r.tier === tier) &&
      (r.p === null || r.p <= pMax) &&
      (!s || [r.key, r.alias, r.provenance, r.museum].some((v) => v?.toLowerCase().includes(s))));
  }, [q, tier, onlyEval, pMax]);
  const ps = EVALUATED.map((r) => r.p).filter((p): p is number => p !== null);

  return (
    <div>
      <SectionTitle icon={<ListOrdered size={14} />} kicker="Niveles 1 y 2 · ranking del corpus" title="Todos los registros, ordenados por evidencia">
        Cada ficha del corpus Medium se alinea con el modelo. Dentro de cada nivel de evidencia se ordena por puntaje normalizado
        (1,0 = reproduce el modelo completo). Haz clic en un registro para ver su alineamiento cuerda por cuerda, calculado en vivo.
      </SectionTitle>

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Stat icon={<Layers size={15} />} label="Evaluados" value={STATS.evaluated} hint={`${STATS.records - STATS.evaluated} fichas con < 4 colgantes`} tone="var(--fg)" />
        <Stat icon={<Activity size={15} />} label="p N1 ≤ 0,01" value={STATS.pn1} hint={`≈ ${STATS.expected} esperados por azar`} tone="var(--ch-approx)" />
        <Stat icon={<Binary size={15} />} label="q N1 ≤ 0,05 (BH)" value={STATS.q1} hint="fallan N2 (orden genérico)" tone="var(--ch-indigo)" />
        <Stat icon={<Target size={15} />} label="Pasan N1 y N2" value={STATS.both} hint="nominal · top 5" tone="var(--ch-exact)" />
      </div>
      <div className="mt-4 grid gap-4 lg:grid-cols-[1.4fr_1fr]">
        <div className="panel p-5">
          <div className="flex items-center gap-2 text-sm font-semibold"><BarChart3 size={16} className="text-ocre" /> Distribución de p N1 en {ps.length} registros</div>
          <div className="text-xs text-faint">Si todo fuera azar, las barras serían planas. El exceso a la izquierda (p &lt; 0,05) es estructura real en el corpus.</div>
          <PHistogram ps={ps} />
        </div>
        <div className="panel p-5">
          <div className="mb-4 flex items-center gap-2 text-sm font-semibold"><Filter size={16} className="text-ocre" /> Niveles de evidencia <span className="text-xs font-normal text-faint">(clic para filtrar)</span></div>
          <Donut data={[1, 2, 3, 4, 5].map((t) => ({ label: `${t} · ${TIER_LABEL[t]}`, value: EVALUATED.filter((r) => r.tier === t).length, color: TIER_COLOR[t] })).filter((d) => d.value > 0)} center={STATS.evaluated} sub="evaluados" size={150} />
          <div className="mt-4 flex flex-wrap gap-2">
            {[1, 2, 3, 4, 5].map((t) => (
              <button key={t} onClick={() => setTier(tier === t ? 0 : t)} className="chip transition" style={{ borderColor: TIER_COLOR[t], background: tier === t ? "var(--tint-2)" : undefined }}>
                <span className="h-2 w-2 rounded-full" style={{ background: TIER_COLOR[t] }} /> nivel {t}
              </button>
            ))}
          </div>
        </div>
      </div>

      <Collapsible className="mt-4" icon={<HelpCircle size={16} />} title="¿Cómo leer los niveles de evidencia y las columnas?" summary="Qué significa cada nivel, N1, N2, q (Benjamini-Hochberg) y el puntaje normalizado">
        <div className="grid gap-4 text-sm md:grid-cols-2">
          <ul className="space-y-2">
            {[1, 2, 3, 4, 5].map((t) => (
              <li key={t} className="flex items-start gap-2"><span className="mt-1 h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: TIER_COLOR[t] }} /><span><strong>Nivel {t}</strong> · {TIER_LABEL[t]}</span></li>
            ))}
          </ul>
          <dl className="space-y-2 text-muted">
            <div><dt className="inline font-semibold text-fg">p N1</dt> <dd className="inline">· probabilidad de un puntaje igual o mayor barajando los valores del propio quipu.</dd></div>
            <div><dt className="inline font-semibold text-fg">p N2</dt> <dd className="inline">· igual, pero barajando el orden de las rachas del modelo (señuelos): mide si el orden de Huánuco es específico.</dd></div>
            <div><dt className="inline font-semibold text-fg">q N1</dt> <dd className="inline">· p corregido por comparaciones múltiples (Benjamini-Hochberg) sobre los 575 registros.</dd></div>
            <div><dt className="inline font-semibold text-fg">Puntaje</dt> <dd className="inline">· puntaje del alineamiento dividido por el del modelo contra sí mismo (1,0 = copia completa).</dd></div>
          </dl>
        </div>
      </Collapsible>

      <div className="panel mt-4 p-4">
        <div className="grid gap-3 md:grid-cols-[2fr_1.4fr_1fr_auto]">
          <div className="relative"><Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint" /><input className="input !pl-9" placeholder="Buscar por QU, KH, alias (UR144…), procedencia o museo" value={q} onChange={(e) => setQ(e.target.value)} /></div>
          <select className="input" value={tier} onChange={(e) => setTier(parseInt(e.target.value))}>
            <option value={0}>Todos los niveles de evidencia</option>
            {Object.entries(TIER_LABEL).map(([k, v]) => <option key={k} value={k}>{k} · {v}</option>)}
          </select>
          <select className="input" value={pMax} onChange={(e) => setPMax(parseFloat(e.target.value))}>
            <option value={1}>Cualquier p N1</option><option value={0.05}>p N1 ≤ 0.05</option><option value={0.01}>p N1 ≤ 0.01</option>
          </select>
          <label className="flex items-center gap-2 text-sm text-muted"><input type="checkbox" checked={onlyEval} onChange={(e) => setOnlyEval(e.target.checked)} /> Solo evaluados</label>
        </div>
        <div className="mt-2 text-xs text-faint">{rows.length} registros · resultados de {META.generated.slice(0, 16).replace("T", " ")} UTC · {META.perms} permutaciones (refinado {META.refine} en los 30 mejores) · semilla {META.seed}</div>
        <div className="mt-3 max-h-[620px] overflow-auto rounded-xl border border-line">
          <table className="table">
            <thead><tr><th>#</th><th>Evidencia</th><th>Registro</th><th>Alias · procedencia</th><th>Escala</th><th>Puntaje</th><th>Exactas</th><th>Pares</th><th>p N1</th><th>q N1</th><th>p N2</th></tr></thead>
            <tbody>
              {rows.slice(0, 400).map((r) => (
                <tr key={r.key} style={{ background: r.rank <= 5 && r.evaluated ? "color-mix(in oklab, var(--ch-exact) 8%, transparent)" : undefined }}>
                  <td className="mono text-faint">{r.rank <= 5 && r.evaluated ? <span className="font-bold" style={{ color: "var(--ch-exact)" }}>★ {r.rank}</span> : r.rank}</td>
                  <td><span className="chip whitespace-nowrap" title={TIER_LABEL[r.tier]} style={{ borderColor: TIER_COLOR[r.tier] }}><span className="h-2 w-2 rounded-full" style={{ background: TIER_COLOR[r.tier] }} />{r.tier}</span></td>
                  <td><Link className="mono hover:underline" style={{ color: "var(--indigo)" }} href={`/ficha?key=${encodeURIComponent(r.key)}`}>{r.key}</Link></td>
                  <td><div className="font-medium">{r.alias?.split(";").pop() ?? "—"}</div>{r.provenance && <div className="flex items-center gap-1 text-xs text-faint"><MapPin size={10} />{r.provenance}</div>}</td>
                  <td className="text-xs text-muted">{r.scale_label ?? "—"}</td>
                  <td>
                    <div className="flex items-center gap-2">
                      <div className="h-1.5 w-16 overflow-hidden rounded-full" style={{ background: "var(--tint-2)" }}>
                        <div className="h-full rounded-full" style={{ width: `${Math.max(0, Math.min(1, r.norm)) * 100}%`, background: "linear-gradient(90deg,var(--cochinilla),var(--ocre))" }} />
                      </div>
                      <span className="mono text-xs">{r.norm.toFixed(3)}</span>
                    </div>
                  </td>
                  <td className="mono">{r.exact}</td>
                  <td className="mono">{r.pairs}</td>
                  <td><PDot p={r.p} alpha={0.01} /></td>
                  <td className="mono text-muted">{r.q?.toFixed(3) ?? "—"}</td>
                  <td><PDot p={r.p_decoy} alpha={0.05} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
