"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowDown, ArrowUp, ChevronDown, Info, MapPin, Minus, Scissors, Shuffle, SlidersHorizontal, Sparkles, Trophy, Users } from "lucide-react";
import models from "@/lib/models.json";
import { api, DEFAULT_WEIGHTS, type RerankResult, type Weights } from "@/lib/api";
import { WeightsPanel } from "@/components/weights-panel";
import { ErrorBox, SectionTitle, Spinner, Stat } from "@/components/ui";
import { Telar, TelarLegend } from "@/components/charts";
import { TIER_COLOR, TIER_LABEL } from "@/lib/data";

const MODEL = (models as Record<string, { cords: { service: string; block: string; value: number }[] }>).huanuco_canonico.cords;

function PCell({ p, alpha }: { p: number | null; alpha: number }) {
  if (p === null) return <span className="text-faint">—</span>;
  const pass = p <= alpha;
  return <span className="mono text-xs" style={{ color: pass ? "var(--ch-exact)" : "var(--muted)" }}>{p.toFixed(4)}{pass ? " ✓" : ""}</span>;
}

export default function Pesos() {
  const router = useRouter();
  const [w, setW] = useState<Weights>(DEFAULT_WEIGHTS);
  const [pMax, setPMax] = useState(0.01);
  const [res, setRes] = useState<RerankResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [all, setAll] = useState(false);

  useEffect(() => {
    let alive = true;
    setLoading(true); setErr(null);
    const t = setTimeout(() => {
      api.rerank("huanuco_canonico", w, pMax).then((r) => alive && setRes(r)).catch((e) => alive && setErr(String(e.message ?? e))).finally(() => alive && setLoading(false));
    }, 350);
    return () => { alive = false; clearTimeout(t); };
  }, [w, pMax]);

  const baseOrder = res ? [...res.candidates].sort((a, b) => a.tier - b.tier || b.base_norm - a.base_norm).map((c) => c.key) : [];
  const fifth = res?.candidates[4], sixth = res?.candidates[5];
  const shown = res ? (all ? res.candidates : res.candidates.slice(0, 10)) : [];
  const maxNorm = res ? Math.max(...res.candidates.map((c) => Math.max(c.norm, c.base_norm)), 0.01) : 1;

  return (
    <div className="space-y-5">
      <SectionTitle icon={<SlidersHorizontal size={14} />} kicker="Nivel 2 · sensibilidad del ranking" title="¿El top 5 depende de nuestras decisiones?">
        Mueve los pesos: el motor realinea en vivo a todos los candidatos y los reordena dentro de su nivel de evidencia.
        Si el top 5 se mantiene (Jaccard = 1), la selección no depende de una elección arbitraria.
      </SectionTitle>

      <div className="panel p-5">
        <WeightsPanel w={w} onChange={setW} />
        <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-line pt-4 text-sm text-muted">
          <span className="flex items-center gap-1.5"><Users size={15} /> Candidatos con p N1 ≤</span>
          {[0.01, 0.02, 0.05].map((p) => (
            <button key={p} className={`btn !py-1.5 ${pMax === p ? "btn-primary" : ""}`} onClick={() => setPMax(p)}>{p}</button>
          ))}
          <span className="ml-auto">{loading && <Spinner label="Realineando candidatos…" />}</span>
        </div>
      </div>

      {err && <ErrorBox error={err} />}

      {res && (
        <div className="space-y-5" style={{ opacity: loading ? 0.6 : 1, transition: "opacity .2s" }}>
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-[1fr_1fr_1.3fr_1.8fr]">
            <Stat icon={<Shuffle size={15} />} label="Estabilidad del top 5" value={res.jaccard.toFixed(2)} tone={res.jaccard === 1 ? "var(--ch-exact)" : "var(--ch-approx)"}
              hint={res.jaccard === 1 ? "Jaccard: mismo conjunto que el publicado" : "Jaccard: el conjunto cambió"} />
            <Stat icon={<Users size={15} />} label="Candidatos realineados" value={res.candidates.length} hint={`p N1 ≤ ${pMax}`} tone="var(--fg)" />
            <div className="panel-flat p-4">
              <div className="flex items-center justify-between text-[11px] uppercase tracking-wider text-muted">Top 5 con estos pesos <Trophy size={15} className="text-ocre" /></div>
              <ol className="mt-2 space-y-1 text-sm">
                {res.top5.map((k, i) => {
                  const c = res.candidates.find((x) => x.key === k)!;
                  return <li key={k} className="flex items-center gap-2"><span className="mono w-4 text-faint">{i + 1}</span><span className="font-medium">{c.alias?.split(";").pop()}</span><span className="ml-auto mono text-xs text-ocre">{c.norm.toFixed(3)}</span></li>;
                })}
              </ol>
            </div>
            {fifth && sixth && (
              <div className="panel-flat p-4">
                <div className="flex items-center justify-between text-[11px] uppercase tracking-wider text-muted">Corte entre el 5.º y el 6.º <Scissors size={15} className="text-ocre" /></div>
                <div className="mt-2 grid grid-cols-2 gap-2">
                  {[fifth, sixth].map((c, i) => (
                    <div key={c.key} className="rounded-xl p-2.5" style={{ background: "var(--inset)", borderLeft: `3px solid ${i === 0 ? "var(--ch-exact)" : "var(--ch-mismatch)"}` }}>
                      <div className="text-[11px] text-faint">{i === 0 ? "5.º · dentro" : "6.º · fuera"}</div>
                      <div className="font-semibold">{c.alias?.split(";").pop()}</div>
                      <div className="text-xs text-muted">nivel {c.tier} · <span className="mono text-ocre">{c.norm.toFixed(3)}</span></div>
                    </div>
                  ))}
                </div>
                <p className="mt-2 text-xs text-muted">
                  {fifth.tier !== sixth.tier
                    ? `Decide la evidencia: el 6.º ${sixth.norm > fifth.norm ? "tiene más puntaje pero " : ""}no pasa N2 (nivel ${sixth.tier}).`
                    : `Mismo nivel: decide el puntaje (diferencia ${(fifth.norm - sixth.norm).toFixed(3)}).`}
                </p>
              </div>
            )}
          </div>

          <div className="panel p-5">
            <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
              <div>
                <div className="flex items-center gap-2 font-semibold"><Sparkles size={16} className="text-ocre" /> Telar en vivo · los 12 primeros con estos pesos</div>
                <div className="text-xs text-faint">Filas resaltadas: top 5 publicado. Clic en una fila para abrir su ficha.</div>
              </div>
              <TelarLegend />
            </div>
            <Telar rows={res.candidates.slice(0, 12).map((c, i) => ({ key: c.key, alias: c.alias, rank: i + 1, norm: c.norm, kinds: c.kinds }))} model={MODEL}
              highlight={res.base_top5} onPick={(k) => router.push(`/ficha?key=${encodeURIComponent(k)}`)} />
          </div>

          <div className="panel p-5">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div className="font-semibold">Nuevo orden de los candidatos</div>
              <div className="flex items-center gap-1.5 text-xs text-faint"><Info size={12} /> p y nivel de evidencia son los publicados; aquí se recalculan puntaje y orden.</div>
            </div>
            <div className="overflow-x-auto rounded-xl border border-line">
              <table className="table">
                <thead><tr><th className="w-20">Puesto</th><th>Registro</th><th>Nivel</th><th className="min-w-[240px]">Puntaje (actual · publicado)</th><th>Escala</th><th>p N1</th><th>p N2</th></tr></thead>
                <tbody>
                  {shown.map((c, i) => {
                    const d = baseOrder.indexOf(c.key) - i;
                    const delta = c.norm - c.base_norm;
                    return (
                      <tr key={c.key} style={{ background: i < 5 ? "color-mix(in oklab, var(--ch-exact) 8%, transparent)" : undefined, borderTop: i === 5 ? "2px dashed var(--border-strong)" : undefined }}>
                        <td>
                          <div className="flex items-center gap-2">
                            <span className="mono text-base font-semibold">{i + 1}</span>
                            {d > 0 ? <span className="inline-flex items-center text-xs" style={{ color: "var(--ch-exact)" }}><ArrowUp size={12} />{d}</span>
                              : d < 0 ? <span className="inline-flex items-center text-xs" style={{ color: "var(--ch-mismatch)" }}><ArrowDown size={12} />{-d}</span>
                                : <Minus size={12} className="text-faint" />}
                          </div>
                        </td>
                        <td>
                          <Link href={`/ficha?key=${encodeURIComponent(c.key)}`} className="group block">
                            <span className="font-medium group-hover:underline">{c.alias?.split(";").pop() ?? c.key}</span>
                            {res.base_top5.includes(c.key) && <span className="ml-1.5 text-xs" style={{ color: "var(--ch-exact)" }} title="En el top 5 publicado">★</span>}
                            <div className="flex flex-wrap items-center gap-x-2 text-xs text-faint"><span className="mono">{c.key}</span>{c.provenance && <span className="flex items-center gap-0.5"><MapPin size={10} />{c.provenance}</span>}</div>
                          </Link>
                        </td>
                        <td><span className="chip whitespace-nowrap" title={TIER_LABEL[c.tier]} style={{ borderColor: TIER_COLOR[c.tier] }}><span className="h-2 w-2 rounded-full" style={{ background: TIER_COLOR[c.tier] }} />{c.tier}</span></td>
                        <td>
                          <div className="flex items-center gap-2">
                            <div className="relative h-2 flex-1 rounded-full" style={{ background: "var(--ch-grid)" }}>
                              <div className="absolute inset-y-0 left-0 rounded-full" style={{ width: `${(c.norm / maxNorm) * 100}%`, background: "var(--ch-approx)", transition: "width .4s" }} />
                              <div className="absolute -top-1 h-4 w-0.5 rounded" style={{ left: `${(c.base_norm / maxNorm) * 100}%`, background: "var(--fg)", opacity: 0.6 }} title={`Publicado ${c.base_norm.toFixed(3)}`} />
                            </div>
                            <span className="mono w-12 text-right text-xs">{c.norm.toFixed(3)}</span>
                            <span className="mono w-12 text-right text-[11px]" style={{ color: Math.abs(delta) < 0.0005 ? "var(--faint)" : delta > 0 ? "var(--ch-exact)" : "var(--ch-mismatch)" }}>
                              {Math.abs(delta) < 0.0005 ? "=" : `${delta > 0 ? "+" : ""}${delta.toFixed(3)}`}
                            </span>
                          </div>
                        </td>
                        <td className="whitespace-nowrap text-xs text-muted">{c.scale_label}</td>
                        <td><PCell p={c.p} alpha={0.01} /></td>
                        <td><PCell p={c.p_decoy} alpha={0.05} /></td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            {res.candidates.length > 10 && (
              <button className="btn mx-auto mt-3 flex" onClick={() => setAll(!all)}>
                <ChevronDown size={15} style={{ transform: all ? "rotate(180deg)" : undefined }} /> {all ? "Mostrar solo los 10 primeros" : `Ver los ${res.candidates.length} candidatos`}
              </button>
            )}
            <p className="mt-2 text-center text-[11px] text-faint">La marca vertical de cada barra es el puntaje publicado; la línea discontinua separa el top 5.</p>
          </div>
        </div>
      )}
    </div>
  );
}
