"use client";

import { Suspense, useCallback, useEffect, useMemo, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { Dices, ExternalLink, Play } from "lucide-react";
import { api, DEFAULT_WEIGHTS, type AlignResult, type NullsResult, type Weights } from "@/lib/api";
import { EVALUATED, ROWS, TIER_COLOR, TIER_LABEL } from "@/lib/data";
import { AlignmentView } from "@/components/alignment-view";
import { WeightsPanel } from "@/components/weights-panel";
import { ErrorBox, NullHistogram, SectionTitle, Spinner, Stat, Verdict } from "@/components/ui";

function FichaInner() {
  const params = useSearchParams();
  const router = useRouter();
  const key = params.get("key") ?? EVALUATED[0].key;
  const [model, setModel] = useState("huanuco_canonico");
  const [w, setW] = useState<Weights>(DEFAULT_WEIGHTS);
  const [a, setA] = useState<AlignResult | null>(null);
  const [nulls, setNulls] = useState<NullsResult | null>(null);
  const [perms, setPerms] = useState(199);
  const [seed, setSeed] = useState(2026);
  const [loading, setLoading] = useState(false);
  const [nLoading, setNLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const row = useMemo(() => ROWS.find((r) => r.key === key), [key]);

  useEffect(() => {
    let alive = true;
    setLoading(true); setErr(null); setNulls(null);
    const t = setTimeout(() => {
      api.align(key, model, w).then((r) => alive && setA(r)).catch((e) => alive && setErr(String(e.message ?? e))).finally(() => alive && setLoading(false));
    }, 250);
    return () => { alive = false; clearTimeout(t); };
  }, [key, model, w]);

  const runNulls = useCallback(() => {
    setNLoading(true); setErr(null);
    api.nulls(key, model, w, perms, seed).then(setNulls).catch((e) => setErr(String(e.message ?? e))).finally(() => setNLoading(false));
  }, [key, model, w, perms, seed]);

  return (
    <div>
      <SectionTitle kicker="Nivel 1 · buscador visual en vivo" title="Ficha de evidencia">
        El motor alinea el registro elegido con el modelo en este momento. Cambia el registro, el modelo o los pesos y observa qué cuerdas
        coinciden, cuáles no y qué datos faltan.
      </SectionTitle>

      <div className="panel mb-6 grid gap-3 p-4 md:grid-cols-[2fr_1.2fr]">
        <select className="input" value={key} onChange={(e) => router.replace(`/ficha?key=${encodeURIComponent(e.target.value)}`)}>
          {EVALUATED.map((r) => <option key={r.key} value={r.key}>#{r.rank} · {r.key} · {r.alias ?? ""} · {r.provenance ?? ""}</option>)}
        </select>
        <select className="input" value={model} onChange={(e) => setModel(e.target.value)}>
          <option value="huanuco_canonico">Modelo canónico (23 cuerdas)</option>
          <option value="huanuco_1549">Versión 1549 con tambo (26 cuerdas)</option>
        </select>
      </div>

      {row && (
        <div className="mb-4 flex flex-wrap items-center gap-3">
          <h2 className="display text-2xl font-semibold">{row.key} <span className="text-muted">· {row.alias ?? "sin alias"}</span></h2>
          <span className="chip" style={{ color: TIER_COLOR[row.tier], borderColor: TIER_COLOR[row.tier] }}>{row.tier} · {TIER_LABEL[row.tier]}</span>
          <span className="text-sm text-muted">{row.museum ?? "—"} · procedencia: {row.provenance ?? "—"}</span>
          {row.image_url && <a className="chip hover:underline" href={row.image_url} target="_blank" rel="noreferrer">Khipu Field Guide <ExternalLink size={12} /></a>}
        </div>
      )}

      {err && <div className="mb-4"><ErrorBox error={err} /></div>}

      <div className="grid gap-6 xl:grid-cols-[1fr_330px]">
        <div className="min-w-0 space-y-6">
          {a ? (
            <>
              <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
                <Stat label="Puntaje (0–1)" value={a.norm.toFixed(3)} tone="var(--ocre)" />
                <Stat label="Escala" value={<span className="text-xl">{a.scale_label}</span>} />
                <Stat label="Exactas / aprox." value={`${a.exact} / ${a.approx}`} tone="var(--jade)" />
                <Stat label="Pares iguales" value={a.pairs} />
                <Stat label="Sin dato" value={a.missing} hint="vacío ≠ cero" />
              </div>
              <div style={{ opacity: loading ? 0.5 : 1, transition: "opacity .2s" }}><AlignmentView a={a} model={model} /></div>
            </>
          ) : loading ? <div className="panel p-8"><Spinner /></div> : null}

          <div className="panel p-5">
            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <div className="kicker">Nivel 3 · ¿podría ser casualidad?</div>
                <h3 className="display mt-1 text-xl font-semibold">Dos modelos nulos, calculados ahora</h3>
                <p className="mt-1 max-w-2xl text-sm text-muted">
                  <strong className="text-fg">N1</strong>: barajamos los valores del propio quipu. <strong className="text-fg">N2</strong>: barajamos las rachas del modelo
                  (señuelos). Si la línea verde queda dentro de la nube ámbar, el parecido es genérico y no específico de Huánuco.
                </p>
              </div>
              <div className="flex flex-wrap items-end gap-2">
                <label className="text-xs text-muted">Réplicas
                  <select className="input mt-1 !w-28" value={perms} onChange={(e) => setPerms(parseInt(e.target.value))}>
                    {[99, 199, 499, 999].map((n) => <option key={n} value={n}>{n}</option>)}
                  </select>
                </label>
                <label className="text-xs text-muted">Semilla
                  <input className="input mt-1 !w-28 mono" type="number" value={seed} onChange={(e) => setSeed(parseInt(e.target.value) || 0)} />
                </label>
                <button className="btn" onClick={() => setSeed(Math.floor(Math.random() * 1e6))} aria-label="Semilla aleatoria"><Dices size={16} /></button>
                <button className="btn btn-primary" onClick={runNulls} disabled={nLoading}><Play size={15} /> Calcular nulos</button>
              </div>
            </div>
            <div className="mt-4">
              {nLoading && <Spinner label={`Barajando ${perms} veces cada modelo nulo…`} />}
              {nulls && !nLoading && (
                <div className="space-y-3">
                  <NullHistogram n1={nulls.n1} n2={nulls.n2} observed={nulls.observed} pN1={nulls.p_n1} pN2={nulls.p_n2} />
                  <Verdict pN1={nulls.p_n1} pN2={nulls.p_n2} />
                  {row?.p != null && (
                    <p className="text-xs text-faint">Resultado publicado (pesos por defecto): p N1 = {row.p.toFixed(4)} · p N2 = {row.p_decoy?.toFixed(4) ?? "—"}.
                      Con {nulls.perms} réplicas el valor p mínimo posible es {(1 / (nulls.perms + 1)).toFixed(4)}.</p>
                  )}
                </div>
              )}
              {!nulls && !nLoading && <p className="text-sm text-faint">Pulsa «Calcular nulos» para ver las distribuciones.</p>}
            </div>
          </div>

          {a?.sums && (
            <div className="panel p-5">
              <h3 className="display text-lg font-semibold">Contabilidad explícita</h3>
              <p className="text-sm text-muted">{a.sums.count} relaciones de suma entre cuerdas · profundidad {a.sums.depth}</p>
              {a.sums.examples.length > 0 && <pre className="mono mt-2 overflow-x-auto rounded-xl p-3 text-xs" style={{ background: "var(--inset)" }}>{a.sums.examples.join("\n")}</pre>}
            </div>
          )}
        </div>

        <aside className="space-y-4">
          <div className="panel sticky top-24 p-5">
            <div className="kicker">Pesos del alineamiento</div>
            <p className="mb-3 mt-1 text-xs text-faint">Cada cambio vuelve a ejecutar el motor.</p>
            <WeightsPanel w={w} onChange={setW} compact />
            {loading && <div className="mt-3"><Spinner label="Realineando…" /></div>}
          </div>
        </aside>
      </div>
    </div>
  );
}

export default function Ficha() {
  return <Suspense fallback={<Spinner />}><FichaInner /></Suspense>;
}
