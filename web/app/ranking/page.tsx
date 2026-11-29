"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { EVALUATED, ROWS, STATS, TIER_COLOR, TIER_LABEL, META } from "@/lib/data";
import { SectionTitle, Stat } from "@/components/ui";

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
          fill={i === 0 ? "var(--cochinilla)" : "var(--lana)"} opacity={i === 0 ? 0.95 : 0.55} />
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
      <SectionTitle kicker="Niveles 1 y 2 · ranking del corpus" title="Todos los registros, ordenados por evidencia">
        Cada ficha del corpus Medium se alinea con el modelo. Dentro de cada nivel de evidencia se ordena por puntaje normalizado
        (1,0 = reproduce el modelo completo). Haz clic en un registro para ver su alineamiento cuerda por cuerda, calculado en vivo.
      </SectionTitle>

      <div className="grid gap-4 lg:grid-cols-[1fr_1.1fr]">
        <div className="grid grid-cols-2 gap-3">
          <Stat label="Evaluados" value={STATS.evaluated} hint={`${STATS.records - STATS.evaluated} fichas con < 4 colgantes`} />
          <Stat label="p N1 ≤ 0.01" value={STATS.pn1} hint={`≈ ${STATS.expected} esperados por azar`} tone="var(--ocre)" />
          <Stat label="q N1 ≤ 0.05 (BH)" value={STATS.q1} hint="fallan N2 (orden genérico)" tone="var(--indigo)" />
          <Stat label="Pasan N1 y N2" value={STATS.both} hint="nominal · top 5" tone="var(--jade)" />
        </div>
        <div className="panel p-4">
          <div className="text-sm font-semibold">Distribución de p N1 en {ps.length} registros</div>
          <div className="text-xs text-faint">El exceso en la barra roja (p &lt; 0,05) indica que hay más estructura de la que daría el azar.</div>
          <PHistogram ps={ps} />
        </div>
      </div>

      <div className="panel mt-6 p-4">
        <div className="grid gap-3 md:grid-cols-[2fr_1.4fr_1fr_auto]">
          <input className="input" placeholder="Buscar por QU, KH, alias (UR144…), procedencia o museo" value={q} onChange={(e) => setQ(e.target.value)} />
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
                <tr key={r.key}>
                  <td className="mono text-faint">{r.rank}</td>
                  <td><span className="chip" style={{ borderColor: TIER_COLOR[r.tier], color: TIER_COLOR[r.tier] }} title={TIER_LABEL[r.tier]}>{r.tier}</span></td>
                  <td><Link className="mono hover:underline" style={{ color: "var(--indigo)" }} href={`/ficha?key=${encodeURIComponent(r.key)}`}>{r.key}</Link></td>
                  <td><div>{r.alias ?? "—"}</div><div className="text-xs text-faint">{r.provenance ?? ""}</div></td>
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
                  <td className="mono" style={{ color: r.p !== null && r.p <= 0.01 ? "var(--ocre)" : undefined }}>{r.p?.toFixed(4) ?? "—"}</td>
                  <td className="mono text-muted">{r.q?.toFixed(3) ?? "—"}</td>
                  <td className="mono" style={{ color: r.p_decoy !== null && r.p_decoy <= 0.05 ? "var(--jade)" : undefined }}>{r.p_decoy?.toFixed(4) ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
