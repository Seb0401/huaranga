"use client";

import { Suspense, useCallback, useEffect, useMemo, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { Calculator, ChevronLeft, ChevronRight, Dices, ExternalLink, Info, Landmark, Link2, MapPin, Play, Ruler, ScanSearch, ShieldCheck, SlidersHorizontal } from "lucide-react";
import { api, DEFAULT_WEIGHTS, type AlignResult, type NullsResult, type Weights } from "@/lib/api";
import { EVALUATED, ROWS, TIER_COLOR, TIER_LABEL } from "@/lib/data";
import { AlignmentView } from "@/components/alignment-view";
import { WeightsPanel } from "@/components/weights-panel";
import { ErrorBox, SectionTitle, Spinner, Verdict } from "@/components/ui";
import { Gauge, KindBar, NullDensity, PMeter } from "@/components/charts";
import { Collapsible } from "@/components/collapsible";

function FichaInner() {
  const params = useSearchParams();
  const router = useRouter();
  const key = params.get("key") ?? EVALUATED[0].key;
  const [model, setModel] = useState("huanuco_canonico");
  const [w, setW] = useState<Weights>(DEFAULT_WEIGHTS);
  const [showW, setShowW] = useState(false);
  const [a, setA] = useState<AlignResult | null>(null);
  const [nulls, setNulls] = useState<NullsResult | null>(null);
  const [perms, setPerms] = useState(199);
  const [seed, setSeed] = useState(2026);
  const [loading, setLoading] = useState(false);
  const [nLoading, setNLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const row = useMemo(() => ROWS.find((r) => r.key === key), [key]);
  const idx = EVALUATED.findIndex((r) => r.key === key);
  const go = (k: string) => router.replace(`/ficha?key=${encodeURIComponent(k)}`);
  const custom = JSON.stringify(w) !== JSON.stringify(DEFAULT_WEIGHTS);

  useEffect(() => {
    let alive = true;
    setLoading(true); setErr(null); setNulls(null);
    const t = setTimeout(() => {
      api.align(key, model, w).then((r) => {
        if (!alive) return;
        setA(r);
        // Primera vista con los nulos ya calculados (199 réplicas, semilla publicada)
        setNLoading(true);
        api.nulls(key, model, w, 199, 2026).then((n) => alive && setNulls(n)).catch(() => {}).finally(() => alive && setNLoading(false));
      }).catch((e) => alive && setErr(String(e.message ?? e))).finally(() => alive && setLoading(false));
    }, 250);
    return () => { alive = false; clearTimeout(t); };
  }, [key, model, w]);

  const runNulls = useCallback(() => {
    setNLoading(true); setErr(null);
    api.nulls(key, model, w, perms, seed).then(setNulls).catch((e) => setErr(String(e.message ?? e))).finally(() => setNLoading(false));
  }, [key, model, w, perms, seed]);

  return (
    <div className="space-y-5">
      <SectionTitle icon={<ScanSearch size={14} />} kicker="Nivel 1 · buscador visual en vivo" title="Ficha de evidencia">
        El motor alinea el registro elegido con el modelo en este momento: qué cuerdas coinciden, cuáles no y qué datos faltan.
      </SectionTitle>

      {/* Barra de controles */}
      <div className="panel p-3">
        <div className="flex flex-wrap items-center gap-2">
          <button className="btn !px-2.5 !py-2" disabled={idx <= 0} onClick={() => go(EVALUATED[idx - 1].key)} aria-label="Registro anterior"><ChevronLeft size={16} /></button>
          <select className="input !w-auto min-w-0 flex-1" value={key} onChange={(e) => go(e.target.value)}>
            {EVALUATED.map((r) => <option key={r.key} value={r.key}>#{r.rank} · {r.key} · {r.alias ?? ""} · {r.provenance ?? ""}</option>)}
          </select>
          <button className="btn !px-2.5 !py-2" disabled={idx >= EVALUATED.length - 1} onClick={() => go(EVALUATED[idx + 1].key)} aria-label="Registro siguiente"><ChevronRight size={16} /></button>
          <select className="input !w-auto" value={model} onChange={(e) => setModel(e.target.value)}>
            <option value="huanuco_canonico">Modelo canónico · 23 cuerdas</option>
            <option value="huanuco_1549">Versión 1549 con tambo · 26</option>
          </select>
          <button className={`btn ${showW ? "btn-primary" : ""}`} onClick={() => setShowW(!showW)} aria-expanded={showW}>
            <SlidersHorizontal size={15} /> Pesos {custom && <span className="h-2 w-2 rounded-full" style={{ background: "var(--ch-approx)" }} title="Pesos modificados" />}
          </button>
          {loading && <Spinner label="Alineando…" />}
        </div>
        <div className="grid transition-all duration-300" style={{ gridTemplateRows: showW ? "1fr" : "0fr" }}>
          <div className="min-h-0 overflow-hidden">
            <div className="mt-3 border-t border-line px-2 pt-4">
              <p className="mb-3 flex items-center gap-1.5 text-xs text-faint"><Info size={12} /> Cada cambio vuelve a ejecutar el motor sobre este registro. Para ver el efecto en todo el ranking, usa la página Pesos.</p>
              <WeightsPanel w={w} onChange={setW} />
            </div>
          </div>
        </div>
      </div>

      {err && <ErrorBox error={err} />}

      {/* Cabecera: identidad + métricas */}
      {row && a && (
        <div className="panel grid gap-0 overflow-hidden lg:grid-cols-[1.1fr_auto_1.2fr_1.1fr]" style={{ opacity: loading ? 0.6 : 1, transition: "opacity .2s" }}>
          <div className="p-5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="chip mono">#{row.rank}</span>
              <span className="chip" style={{ borderColor: TIER_COLOR[row.tier] }}><span className="h-2 w-2 rounded-full" style={{ background: TIER_COLOR[row.tier] }} />{TIER_LABEL[row.tier]}</span>
            </div>
            <h2 className="display mt-2 text-3xl font-semibold">{row.alias?.split(";").pop() ?? row.quipu_id}</h2>
            <div className="mono text-xs text-faint">{row.key}</div>
            <div className="mt-3 space-y-1 text-sm text-muted">
              <div className="flex items-start gap-1.5"><MapPin size={14} className="mt-0.5 shrink-0" />{row.provenance ?? "procedencia sin registrar"}</div>
              <div className="flex items-start gap-1.5"><Landmark size={14} className="mt-0.5 shrink-0" /><span className="line-clamp-2">{row.museum ?? "—"}</span></div>
            </div>
            <div className="mt-3 flex flex-wrap gap-2 text-xs">
              <span className="chip">{row.n_pendants} colgantes</span>
              <span className="chip">{row.n_missing} sin dato</span>
              {row.image_url && <a className="chip hover:underline" href={row.image_url} target="_blank" rel="noreferrer">Khipu Field Guide <ExternalLink size={11} /></a>}
            </div>
          </div>
          <div className="flex flex-col items-center justify-center border-line px-5 py-4 lg:border-l" style={{ background: "var(--inset)" }}>
            <Gauge value={a.norm} label="puntaje normalizado" />
            <div className="text-[11px] text-faint">1,0 = modelo completo</div>
          </div>
          <div className="space-y-3 border-line p-5 lg:border-l">
            <div className="text-[11px] uppercase tracking-wider text-muted">Las 23 cuerdas del modelo</div>
            <KindBar counts={{ exact: a.exact, approx: a.approx, mismatch: a.mismatch, missing: a.missing }} total={23} />
            <div className="flex flex-wrap gap-2 text-xs">
              <span className="chip"><Ruler size={12} /> {a.scale_label}</span>
              <span className="chip"><Link2 size={12} /> {a.pairs} pares iguales</span>
              <span className="chip">bloques {a.blocks.join(" · ") || "—"}</span>
            </div>
          </div>
          <div className="space-y-3 border-line p-5 lg:border-l">
            <div className="text-[11px] uppercase tracking-wider text-muted">Contra el azar (resultado publicado)</div>
            <PMeter label="p N1 · valores barajados" p={row.p} alpha={0.01} />
            <PMeter label="p N2 · modelos señuelo" p={row.p_decoy} alpha={0.05} />
            <div className="text-[11px] text-faint">Escala logarítmica · la marca es el umbral α</div>
          </div>
        </div>
      )}
      {!a && loading && <div className="panel p-8"><Spinner /></div>}

      {/* Alineamiento a ancho completo */}
      {a && <div style={{ opacity: loading ? 0.5 : 1, transition: "opacity .2s" }}><AlignmentView a={a} model={model} /></div>}

      {/* Nulos */}
      <div className="panel overflow-hidden">
        <div className="grid lg:grid-cols-[320px_1fr]">
          <div className="space-y-4 p-5" style={{ background: "var(--inset)" }}>
            <div className="kicker flex items-center gap-2"><ShieldCheck size={14} /> Nivel 3 · ¿casualidad?</div>
            <h3 className="display text-xl font-semibold">Dos modelos nulos, calculados ahora</h3>
            <ul className="space-y-2 text-sm text-muted">
              <li><strong className="text-fg">N1</strong> baraja los valores del propio quipu: ¿su orden es casual?</li>
              <li><strong className="text-fg">N2</strong> baraja las rachas del modelo: ¿el orden de Huánuco encaja mejor que otros?</li>
            </ul>
            <div className="grid grid-cols-2 gap-2">
              <label className="text-xs text-muted">Réplicas
                <select className="input mt-1" value={perms} onChange={(e) => setPerms(parseInt(e.target.value))}>
                  {[99, 199, 499, 999].map((n) => <option key={n} value={n}>{n}</option>)}
                </select>
              </label>
              <label className="text-xs text-muted">Semilla
                <div className="mt-1 flex gap-1">
                  <input className="input mono" type="number" value={seed} onChange={(e) => setSeed(parseInt(e.target.value) || 0)} />
                  <button className="btn !px-2" onClick={() => setSeed(Math.floor(Math.random() * 1e6))} aria-label="Semilla aleatoria"><Dices size={15} /></button>
                </div>
              </label>
            </div>
            <button className="btn btn-primary w-full justify-center" onClick={runNulls} disabled={nLoading}><Play size={15} /> Calcular nulos</button>
            {nulls && !nLoading && <Verdict pN1={nulls.p_n1} pN2={nulls.p_n2} />}
          </div>
          <div className="flex min-h-[260px] items-center justify-center p-5">
            {nLoading && <Spinner label={`Barajando ${perms} veces cada modelo nulo…`} />}
            {nulls && !nLoading && (
              <div className="w-full">
                <NullDensity n1={nulls.n1} n2={nulls.n2} observed={nulls.observed} pN1={nulls.p_n1} pN2={nulls.p_n2} />
                <p className="mt-1 text-xs text-faint">Con {nulls.perms} réplicas el valor p mínimo posible es {(1 / (nulls.perms + 1)).toFixed(4)}.
                  {row?.p != null && <> Publicado (pesos por defecto, hasta 9.999 réplicas): p N1 = {row.p.toFixed(4)} · p N2 = {row.p_decoy?.toFixed(4) ?? "—"}.</>}</p>
              </div>
            )}
            {!nulls && !nLoading && (
              <div className="text-center text-sm text-faint">
                <ShieldCheck size={36} className="mx-auto mb-2 opacity-40" />
                Pulsa «Calcular nulos» para ver si el parecido resiste al azar.
              </div>
            )}
          </div>
        </div>
      </div>

      {a?.sums && (
        <Collapsible icon={<Calculator size={16} />} title="Contabilidad explícita" summary={`${a.sums.count} relaciones de suma entre cuerdas · profundidad ${a.sums.depth}`}>
          {a.sums.examples.length > 0
            ? <pre className="mono overflow-x-auto rounded-xl p-3 text-xs" style={{ background: "var(--inset)" }}>{a.sums.examples.join("\n")}</pre>
            : <p className="text-sm text-muted">Este registro no tiene cuerdas cuya suma reproduzca otra cuerda (búsqueda de sumas exactas entre colgantes y subsidiarias).</p>}
        </Collapsible>
      )}
    </div>
  );
}

export default function Ficha() {
  return <Suspense fallback={<Spinner />}><FichaInner /></Suspense>;
}
