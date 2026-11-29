"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ArrowDown, ArrowUp, Minus, Shuffle, SlidersHorizontal, Sparkles } from "lucide-react";
import { useRouter } from "next/navigation";
import models from "@/lib/models.json";
import { Telar, TelarLegend } from "@/components/charts";
import { api, DEFAULT_WEIGHTS, type RerankResult, type Weights } from "@/lib/api";
import { WeightsPanel } from "@/components/weights-panel";
import { ErrorBox, SectionTitle, Spinner, Stat } from "@/components/ui";
import { TIER_COLOR } from "@/lib/data";

export default function Pesos() {
  const router = useRouter();
  const MODEL = (models as Record<string, { cords: { service: string; block: string; value: number }[] }>).huanuco_canonico.cords;
  const [w, setW] = useState<Weights>(DEFAULT_WEIGHTS);
  const [pMax, setPMax] = useState(0.01);
  const [res, setRes] = useState<RerankResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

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

  return (
    <div>
      <SectionTitle icon={<SlidersHorizontal size={14} />} kicker="Nivel 2 · sensibilidad del ranking" title="¿El top 5 depende de nuestras decisiones?">
        Mueve los pesos del alineamiento. El motor realinea en vivo a todos los candidatos (p N1 ≤ umbral) y los reordena conservando su nivel de
        evidencia. Si el top 5 se mantiene (Jaccard = 1), la selección no depende de una elección arbitraria de pesos.
      </SectionTitle>

      <div className="panel p-5">
        <WeightsPanel w={w} onChange={setW} />
        <div className="mt-4 flex flex-wrap items-center gap-3 text-sm text-muted">
          Candidatos con p N1 ≤
          {[0.01, 0.02, 0.05].map((p) => (
            <button key={p} className={`btn !py-1.5 ${pMax === p ? "btn-primary" : ""}`} onClick={() => setPMax(p)}>{p}</button>
          ))}
          {loading && <Spinner label="Realineando candidatos…" />}
        </div>
      </div>

      {err && <div className="mt-4"><ErrorBox error={err} /></div>}

      {res && (
        <div className="mt-6 grid gap-6 lg:grid-cols-[320px_1fr]" style={{ opacity: loading ? 0.6 : 1, transition: "opacity .2s" }}>
          <div className="space-y-3">
            <Stat icon={<Shuffle size={15} />} label="Estabilidad del top 5 (Jaccard)" value={res.jaccard.toFixed(2)} tone={res.jaccard === 1 ? "var(--jade)" : "var(--ocre)"}
              hint={res.jaccard === 1 ? "mismo conjunto que el publicado" : "el conjunto cambió frente al publicado"} />
            <Stat label="Candidatos realineados" value={res.candidates.length} />
            {fifth && sixth && (
              <div className="panel p-4 text-sm">
                <div className="kicker">Quinto frente a sexto</div>
                <div className="mt-2 grid grid-cols-2 gap-2">
                  {[fifth, sixth].map((c, i) => (
                    <div key={c.key} className="panel-flat p-3">
                      <div className="text-xs text-faint">{i === 0 ? "5.º" : "6.º"}</div>
                      <div className="mono text-xs">{c.key}</div>
                      <div className="font-semibold">{c.alias?.split(";").pop()}</div>
                      <div className="mono text-ocre">{c.norm.toFixed(3)}</div>
                      <div className="text-xs text-muted">nivel {c.tier} · {c.exact} exactas · {c.pairs} pares</div>
                    </div>
                  ))}
                </div>
                <p className="mt-2 text-xs text-muted">
                  {fifth.tier !== sixth.tier
                    ? `El corte lo decide el nivel de evidencia (N2): el 5.º es nivel ${fifth.tier} y el 6.º nivel ${sixth.tier}.`
                    : `Mismo nivel; el corte lo decide el puntaje (diferencia ${(fifth.norm - sixth.norm).toFixed(3)}).`}
                </p>
              </div>
            )}
          </div>
          <div className="min-w-0 space-y-6">
          <div className="panel p-5">
            <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
              <div className="flex items-center gap-2 font-semibold"><Sparkles size={16} className="text-ocre" /> Telar en vivo · los 12 primeros con estos pesos</div>
              <TelarLegend />
            </div>
            <Telar rows={res.candidates.slice(0, 12).map((c, i) => ({ key: c.key, alias: c.alias, rank: i + 1, norm: c.norm, kinds: c.kinds }))} model={MODEL}
              highlight={res.base_top5} onPick={(k) => router.push(`/ficha?key=${encodeURIComponent(k)}`)} />
          </div>
          <div className="panel p-4">
            <div className="max-h-[640px] overflow-auto rounded-xl border border-line">
              <table className="table">
                <thead><tr><th>Nuevo</th><th>Mov.</th><th>Registro</th><th>Alias · procedencia</th><th>Nivel</th><th>Puntaje</th><th>Publicado</th><th>Escala</th><th>p N1</th><th>p N2</th></tr></thead>
                <tbody>
                  {res.candidates.map((c, i) => {
                    const before = baseOrder.indexOf(c.key);
                    const d = before - i;
                    const inTop = i < 5;
                    return (
                      <tr key={c.key} style={{ background: inTop ? "color-mix(in oklab, var(--jade) 9%, transparent)" : undefined }}>
                        <td className="mono font-semibold">{i + 1}</td>
                        <td>{d > 0 ? <span className="inline-flex items-center text-jade"><ArrowUp size={14} />{d}</span> : d < 0 ? <span className="inline-flex items-center text-cochinilla"><ArrowDown size={14} />{-d}</span> : <Minus size={14} className="text-faint" />}</td>
                        <td><Link className="mono hover:underline" style={{ color: "var(--indigo)" }} href={`/ficha?key=${encodeURIComponent(c.key)}`}>{c.key}</Link>{res.base_top5.includes(c.key) && <span className="ml-1.5 text-xs" style={{ color: "var(--ch-exact)" }} title="En el top 5 publicado">★</span>}</td>
                        <td>{c.alias ?? "—"}<div className="text-xs text-faint">{c.provenance}</div></td>
                        <td><span className="chip" style={{ color: TIER_COLOR[c.tier], borderColor: TIER_COLOR[c.tier] }}>{c.tier}</span></td>
                        <td className="mono text-ocre">{c.norm.toFixed(3)}</td>
                        <td className="mono text-muted">{c.base_norm.toFixed(3)}</td>
                        <td className="text-xs text-muted">{c.scale_label}</td>
                        <td className="mono">{c.p.toFixed(4)}</td>
                        <td className="mono">{c.p_decoy?.toFixed(4) ?? "—"}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <p className="mt-2 text-xs text-faint">Los valores p y el nivel de evidencia son los publicados con los pesos por defecto; aquí solo se recalcula el puntaje y el orden.</p>
          </div>
          </div>
        </div>
      )}
    </div>
  );
}
