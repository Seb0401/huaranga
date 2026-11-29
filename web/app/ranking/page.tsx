"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { EVALUATED, ROWS, STATS, TIER_COLOR, TIER_LABEL, META } from "@/lib/data";
import { SectionTitle, Stat } from "@/components/ui";
import { Donut, EvidenceMap } from "@/components/charts";
import { useRouter } from "next/navigation";
import { ArrowDownUp, ArrowUpRight, ChevronLeft, ChevronRight, Crosshair, Ruler } from "lucide-react";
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

type SortKey = "rank" | "norm" | "exact" | "pairs" | "p" | "p_decoy" | "n_pendants";
const PAGE = 25;

export default function Ranking() {
  const router = useRouter();
  const [sort, setSort] = useState<{ k: SortKey; asc: boolean }>({ k: "rank", asc: true });
  const [page, setPage] = useState(0);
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
  const sorted = useMemo(() => {
    const out = [...rows];
    out.sort((a, b) => {
      const va = (a[sort.k] ?? Infinity) as number, vb = (b[sort.k] ?? Infinity) as number;
      return sort.asc ? va - vb : vb - va;
    });
    return out;
  }, [rows, sort]);
  const pages = Math.max(1, Math.ceil(sorted.length / PAGE));
  const pg = Math.min(page, pages - 1);
  const visible = sorted.slice(pg * PAGE, pg * PAGE + PAGE);
  const th = (k: SortKey, label: string, defAsc = false) => (
    <th>
      <button className="inline-flex items-center gap-1 uppercase hover:text-fg" onClick={() => { setSort(sort.k === k ? { k, asc: !sort.asc } : { k, asc: defAsc }); setPage(0); }}>
        {label}<ArrowDownUp size={11} style={{ opacity: sort.k === k ? 1 : 0.35, color: sort.k === k ? "var(--ocre)" : undefined }} />
      </button>
    </th>
  );
  const mapPoints = EVALUATED.filter((r) => r.p !== null && r.p_decoy !== null).map((r) => ({
    key: r.key, label: r.alias?.split(";").pop() ?? r.quipu_id, sub: r.provenance ?? undefined, p1: r.p!, p2: r.p_decoy!,
    size: 3 + Math.sqrt(Math.max(0, r.norm)) * 9, color: TIER_COLOR[r.tier], top: r.rank <= 5,
  }));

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
      <div className="mt-4 grid gap-4 xl:grid-cols-[1.6fr_1fr]">
        <div className="panel p-5">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <div className="flex items-center gap-2 font-semibold"><Crosshair size={16} className="text-ocre" /> Mapa de evidencia · {mapPoints.length} registros</div>
              <div className="text-xs text-faint">Cada punto es un quipu: tamaño = puntaje, color = nivel. Solo los del cuadrante verde superan las dos pruebas. Clic para abrir la ficha.</div>
            </div>
          </div>
          <EvidenceMap points={mapPoints} onPick={(k) => router.push(`/ficha?key=${encodeURIComponent(k)}`)} />
        </div>
        <div className="grid gap-4">
          <div className="panel p-5">
            <div className="mb-3 flex items-center gap-2 text-sm font-semibold"><Filter size={16} className="text-ocre" /> Niveles de evidencia <span className="text-xs font-normal text-faint">(clic para filtrar la tabla)</span></div>
            <Donut data={[1, 2, 3, 4, 5, 6].map((t) => ({ label: `${t} · ${TIER_LABEL[t]}`, value: EVALUATED.filter((r) => r.tier === t).length, color: TIER_COLOR[t] })).filter((d) => d.value > 0)} center={STATS.evaluated} sub="evaluados" size={130} />
            <div className="mt-3 flex flex-wrap gap-1.5">
              {[3, 4, 5, 6].map((t) => (
                <button key={t} onClick={() => { setTier(tier === t ? 0 : t); setPage(0); }} className="chip transition" style={{ borderColor: TIER_COLOR[t], background: tier === t ? "var(--tint-2)" : undefined }}>
                  <span className="h-2 w-2 rounded-full" style={{ background: TIER_COLOR[t] }} /> nivel {t}
                </button>
              ))}
            </div>
          </div>
          <div className="panel p-5">
            <div className="flex items-center gap-2 text-sm font-semibold"><BarChart3 size={16} className="text-ocre" /> Distribución de p N1</div>
            <div className="text-xs text-faint">Plana si todo fuera azar; la barra roja (p &lt; 0,05) muestra el exceso.</div>
            <PHistogram ps={ps} />
          </div>
        </div>
      </div>

      <Collapsible className="mt-4" icon={<HelpCircle size={16} />} title="¿Cómo leer los niveles de evidencia y las columnas?" summary="Qué significa cada nivel, N1, N2, q (Benjamini-Hochberg) y el puntaje normalizado">
        <div className="grid gap-4 text-sm md:grid-cols-2">
          <ul className="space-y-2">
            {[1, 2, 3, 4, 5, 6].map((t) => (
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
          <div className="relative"><Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint" /><input className="input !pl-9" placeholder="Buscar por QU, KH, alias (UR144…), procedencia o museo" value={q} onChange={(e) => { setQ(e.target.value); setPage(0); }} /></div>
          <select className="input" value={tier} onChange={(e) => setTier(parseInt(e.target.value))}>
            <option value={0}>Todos los niveles de evidencia</option>
            {Object.entries(TIER_LABEL).map(([k, v]) => <option key={k} value={k}>{k} · {v}</option>)}
          </select>
          <select className="input" value={pMax} onChange={(e) => setPMax(parseFloat(e.target.value))}>
            <option value={1}>Cualquier p N1</option><option value={0.05}>p N1 ≤ 0.05</option><option value={0.01}>p N1 ≤ 0.01</option>
          </select>
          <label className="flex items-center gap-2 text-sm text-muted"><input type="checkbox" checked={onlyEval} onChange={(e) => setOnlyEval(e.target.checked)} /> Solo evaluados</label>
        </div>
        <div className="mt-2 text-xs text-faint">{rows.length} registros · resultados de {META.generated.slice(0, 16).replace("T", " ")} UTC · {META.perms} permutaciones (refinado {META.refine} en los 30 mejores) · semilla {META.seed} · clic en un encabezado para ordenar</div>
        <div className="mt-3 overflow-x-auto rounded-xl border border-line">
          <table className="table">
            <thead><tr>{th("rank", "#", true)}<th>Registro</th><th>Nivel</th><th>Escala</th>{th("norm", "Puntaje")}{th("exact", "Exactas")}{th("pairs", "Pares")}{th("p", "p N1", true)}{th("p_decoy", "p N2", true)}<th></th></tr></thead>
            <tbody>
              {visible.map((r) => {
                const top = r.rank <= 5 && r.evaluated;
                return (
                  <tr key={r.key} className="group cursor-pointer" onClick={() => router.push(`/ficha?key=${encodeURIComponent(r.key)}`)}
                    style={{ background: top ? "color-mix(in oklab, var(--ch-exact) 8%, transparent)" : undefined }}>
                    <td className="mono">{top ? <span className="inline-grid h-7 w-7 place-items-center rounded-full text-xs font-bold" style={{ background: "var(--ch-exact)", color: "#08130e" }}>{r.rank}</span> : <span className="text-faint">{r.rank}</span>}</td>
                    <td>
                      <div className="font-medium">{r.alias?.split(";").pop() ?? r.quipu_id}</div>
                      <div className="flex flex-wrap items-center gap-x-2 text-xs text-faint"><span className="mono">{r.key}</span>{r.provenance && <span className="flex items-center gap-0.5"><MapPin size={10} />{r.provenance}</span>}</div>
                    </td>
                    <td><span className="chip whitespace-nowrap" title={TIER_LABEL[r.tier]} style={{ borderColor: TIER_COLOR[r.tier] }}><span className="h-2 w-2 rounded-full" style={{ background: TIER_COLOR[r.tier] }} />{r.tier}</span></td>
                    <td>{r.scale_label ? <span className="chip whitespace-nowrap"><Ruler size={11} />{r.scale_label.split(" ")[0]}</span> : <span className="text-faint">—</span>}</td>
                    <td>
                      <div className="flex items-center gap-2">
                        <div className="h-2 w-20 overflow-hidden rounded-full" style={{ background: "var(--ch-grid)" }}>
                          <div className="h-full rounded-full" style={{ width: `${Math.max(0, Math.min(1, r.norm)) * 100}%`, background: "var(--ch-approx)" }} />
                        </div>
                        <span className="mono text-xs">{r.norm.toFixed(3)}</span>
                      </div>
                    </td>
                    <td><span className="mono">{r.exact}</span><span className="text-xs text-faint">/23</span></td>
                    <td className="mono">{r.pairs}</td>
                    <td><PDot p={r.p} alpha={0.01} /></td>
                    <td><PDot p={r.p_decoy} alpha={0.05} /></td>
                    <td><ArrowUpRight size={15} className="text-faint opacity-0 transition group-hover:opacity-100" /></td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-sm">
          <span className="text-muted">Mostrando {sorted.length ? pg * PAGE + 1 : 0}–{Math.min(sorted.length, pg * PAGE + PAGE)} de {sorted.length}</span>
          <div className="flex items-center gap-1">
            <button className="btn !px-2.5 !py-1.5" disabled={pg === 0} onClick={() => setPage(pg - 1)} aria-label="Página anterior"><ChevronLeft size={15} /></button>
            {Array.from({ length: pages }, (_, i) => i).filter((i) => i === 0 || i === pages - 1 || Math.abs(i - pg) <= 1).map((i, k, arr) => (
              <span key={i} className="flex items-center gap-1">
                {k > 0 && i - arr[k - 1] > 1 && <span className="text-faint">…</span>}
                <button className={`btn !px-3 !py-1.5 ${i === pg ? "btn-primary" : ""}`} onClick={() => setPage(i)}>{i + 1}</button>
              </span>
            ))}
            <button className="btn !px-2.5 !py-1.5" disabled={pg >= pages - 1} onClick={() => setPage(pg + 1)} aria-label="Página siguiente"><ChevronRight size={15} /></button>
          </div>
        </div>
      </div>
    </div>
  );
}
