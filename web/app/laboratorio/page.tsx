"use client";

import { useState } from "react";
import { Beaker, CheckCircle2, Dna, EyeOff, Play, Plus, Shuffle, Sparkles, Trash2, XCircle } from "lucide-react";
import { NullDensity, Gauge, KindBar } from "@/components/charts";
import models from "@/lib/models.json";
import { api, DEFAULT_WEIGHTS, type CustomResult } from "@/lib/api";
import { AlignmentView } from "@/components/alignment-view";
import { QuipuSvg } from "@/components/quipu";
import { ErrorBox, SectionTitle, Spinner, Verdict } from "@/components/ui";

type LabCord = { value: number | null; color: string; group: number };
const MODEL = (models as Record<string, { cords: { value: number; color: string; block: string }[] }>).huanuco_canonico.cords;

function seeded(seed: number) {
  let s = seed % 2147483647; if (s <= 0) s += 2147483646;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
}
const blockId = (b: string) => b.charCodeAt(0) - 64;

const PRESETS: { id: string; label: string; desc: string; expect: "pass" | "fail"; icon: React.ReactNode; make: () => LabCord[] }[] = [
  { id: "exacto", expect: "pass", icon: <CheckCircle2 size={16} />, label: "Huánuco 1:1", desc: "Control positivo: el modelo tal cual.", make: () => MODEL.map((c) => ({ value: c.value, color: c.color, group: blockId(c.block) })) },
  { id: "pachaca", expect: "pass", icon: <Dna size={16} />, label: "Huánuco ÷10", desc: "El mismo reparto registrado en pachacas (unidad de 100).", make: () => MODEL.map((c) => ({ value: Math.round(c.value / 10), color: c.color, group: blockId(c.block) })) },
  {
    id: "ruido", expect: "pass", icon: <Sparkles size={16} />, label: "÷10 + ruido + vacíos", desc: "20 % de valores alterados y 15 % de cuerdas sin nudos.", make: () => {
      const r = seeded(7);
      return MODEL.map((c) => {
        let v: number | null = Math.round(c.value / 10);
        if (r() < 0.2) v = Math.max(1, v + (r() < 0.5 ? -1 : 1) * (1 + Math.floor(r() * 3)));
        if (r() < 0.15) v = null;
        return { value: v, color: c.color, group: blockId(c.block) };
      });
    },
  },
  {
    id: "incrustado", expect: "pass", icon: <EyeOff size={16} />, label: "Incrustado en ruido", desc: "Huánuco ÷10 escondido entre 20 cuerdas aleatorias a cada lado.", make: () => {
      const r = seeded(11);
      const noise = (n: number, g: number) => Array.from({ length: n }, () => ({ value: 1 + Math.floor(r() * 60), color: ["W", "AB", "MB", "KB", "LB"][Math.floor(r() * 5)], group: g }));
      return [...noise(20, 9), ...MODEL.map((c) => ({ value: Math.round(c.value / 10), color: c.color, group: blockId(c.block) })), ...noise(20, 10)];
    },
  },
  {
    id: "barajado", expect: "fail", icon: <Shuffle size={16} />, label: "Huánuco barajado", desc: "Control negativo: mismos valores en otro orden.", make: () => {
      const r = seeded(3);
      const vals = MODEL.map((c) => c.value);
      for (let i = vals.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [vals[i], vals[j]] = [vals[j], vals[i]]; }
      return MODEL.map((c, i) => ({ value: vals[i], color: c.color, group: blockId(c.block) }));
    },
  },
];

export default function Laboratorio() {
  const [cords, setCords] = useState<LabCord[]>(PRESETS[1].make());
  const [preset, setPreset] = useState("pachaca");
  const [res, setRes] = useState<CustomResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [perms, setPerms] = useState(199);

  const update = (i: number, patch: Partial<LabCord>) => setCords(cords.map((c, k) => (k === i ? { ...c, ...patch } : c)));
  const run = () => {
    setLoading(true); setErr(null);
    api.custom(cords.map((c) => ({ value: c.value, color: c.color || null, group: c.group })), "huanuco_canonico", DEFAULT_WEIGHTS, perms, 2026)
      .then(setRes).catch((e) => setErr(String(e.message ?? e))).finally(() => setLoading(false));
  };

  return (
    <div>
      <SectionTitle icon={<Beaker size={14} />} kicker="Nivel 3 · controles en vivo" title="Laboratorio: escribe un quipu y ponlo a prueba">
        Construye un registro cuerda por cuerda o parte de un control. El motor lo trata como una ficha más del corpus: lo alinea con Huánuco,
        elige la escala y lo enfrenta a los dos modelos nulos. Así comprobamos que detecta lo que debe y no inventa lo que no hay.
      </SectionTitle>

      <div className="mb-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        {PRESETS.map((p) => (
          <button key={p.id} onClick={() => { setPreset(p.id); setCords(p.make()); setRes(null); }}
            className="panel p-4 text-left transition hover:-translate-y-0.5"
            style={{ borderColor: preset === p.id ? "var(--cochinilla)" : undefined }}>
            <div className="flex items-center justify-between">
              <span className="icon-badge !h-8 !w-8" style={{ ["--tone" as string]: p.expect === "pass" ? "var(--ch-exact)" : "var(--ch-mismatch)" }}>{p.icon}</span>
              <span className="text-[10px] uppercase tracking-wider" style={{ color: p.expect === "pass" ? "var(--ch-exact)" : "var(--ch-mismatch)" }}>{p.expect === "pass" ? "debe detectarse" : "no debe pasar N2"}</span>
            </div>
            <div className="mt-2 font-semibold">{p.label}</div>
            <div className="mt-1 text-xs text-muted">{p.desc}</div>
          </button>
        ))}
      </div>

      <div className="grid gap-6 xl:grid-cols-[380px_1fr]">
        <div className="panel p-4 xl:sticky xl:top-24 xl:self-start">
          <div className="mb-2 flex items-center justify-between">
            <div className="text-sm font-semibold">{cords.length} colgantes</div>
            <div className="flex gap-2">
              <button className="btn !px-3 !py-1.5" title="Barajar valores" onClick={() => {
                const v = cords.map((c) => c.value); for (let i = v.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [v[i], v[j]] = [v[j], v[i]]; }
                setCords(cords.map((c, i) => ({ ...c, value: v[i] }))); setPreset("");
              }}><Shuffle size={14} /></button>
              <button className="btn !px-3 !py-1.5" title="Añadir cuerda" onClick={() => setCords([...cords, { value: 10, color: "W", group: cords[cords.length - 1]?.group ?? 1 }])}><Plus size={14} /></button>
            </div>
          </div>
          <div className="max-h-[560px] space-y-1 overflow-auto pr-1">
            <div className="grid grid-cols-[28px_1fr_1fr_60px_28px] gap-1 px-1 text-[11px] uppercase tracking-wider text-faint">
              <span>#</span><span>Valor</span><span>Color</span><span>Grupo</span><span />
            </div>
            {cords.map((c, i) => (
              <div key={i} className="grid grid-cols-[28px_1fr_1fr_60px_28px] items-center gap-1">
                <span className="mono text-xs text-faint">{i + 1}</span>
                <input className="input mono !py-1" placeholder="∅" value={c.value ?? ""} onChange={(e) => { setPreset(""); update(i, { value: e.target.value === "" ? null : Math.max(0, parseInt(e.target.value) || 0) }); }} />
                <input className="input mono !py-1" value={c.color} onChange={(e) => { setPreset(""); update(i, { color: e.target.value.toUpperCase() }); }} />
                <input className="input mono !py-1" type="number" value={c.group} onChange={(e) => { setPreset(""); update(i, { group: parseInt(e.target.value) || 0 }); }} />
                <button className="text-faint hover:text-cochinilla" onClick={() => setCords(cords.filter((_, k) => k !== i))} aria-label="Quitar"><Trash2 size={14} /></button>
              </div>
            ))}
          </div>
          <p className="mt-2 text-xs text-faint">Deja el valor vacío para una cuerda sin nudos: el motor no la trata como cero.</p>
        </div>

        <div className="min-w-0 space-y-4">
          <div className="panel weave p-4">
            <div className="overflow-x-auto">
              <QuipuSvg height={210} spacing={20} showKinds={false} cords={cords.map((c, i) => ({ value: c.value, color: c.color, groupStart: i > 0 && cords[i - 1].group !== c.group, tag: String(i + 1) }))} />
            </div>
            <div className="mt-3 flex flex-wrap items-center gap-3">
              <label className="text-xs text-muted">Réplicas por nulo
                <select className="input ml-2 !inline-block !w-24" value={perms} onChange={(e) => setPerms(parseInt(e.target.value))}>
                  {[99, 199, 499, 999].map((n) => <option key={n} value={n}>{n}</option>)}
                </select>
              </label>
              <button className="btn btn-primary" onClick={run} disabled={loading || cords.length < 2}><Play size={15} /> Ejecutar el motor</button>
              {loading && <Spinner />}
            </div>
          </div>
          {err && <ErrorBox error={err} />}
          {!res && !loading && (
            <div className="panel grid gap-4 p-6 md:grid-cols-3">
              {[
                { i: <Dna size={18} />, t: "1 · Elige o escribe", d: "Parte de un control o edita valores, colores y grupos. Un valor vacío es una cuerda sin nudos." },
                { i: <Play size={18} />, t: "2 · Ejecuta", d: "El motor prueba 4 escalas, alinea con Huánuco y baraja tu quipu cientos de veces (N1) y el modelo (N2)." },
                { i: <XCircle size={18} />, t: "3 · Interpreta", d: "Si la línea verde queda fuera de ambas nubes, el parecido no es casual y es específico del orden de Huánuco." },
              ].map((x) => (
                <div key={x.t}><span className="icon-badge">{x.i}</span><div className="mt-2 font-semibold">{x.t}</div><p className="mt-1 text-sm text-muted">{x.d}</p></div>
              ))}
            </div>
          )}
          {res && !loading && (
            <>
              <div className="panel grid gap-5 p-5 md:grid-cols-[auto_1fr]">
                <div className="flex flex-col items-center"><Gauge value={res.norm} label="puntaje normalizado" /></div>
                <div className="space-y-3">
                  <div className="flex flex-wrap gap-2 text-xs"><span className="chip">escala detectada: <strong className="text-ocre">{res.scale_label}</strong></span><span className="chip">{res.pairs} pares iguales</span></div>
                  <KindBar counts={{ exact: res.exact, approx: res.approx, mismatch: res.mismatch, missing: res.missing }} total={23} />
                  <Verdict pN1={res.p_n1} pN2={res.p_n2} />
                </div>
              </div>
              <div className="panel p-4">
                <NullDensity n1={res.n1} n2={res.n2} observed={res.observed} pN1={res.p_n1} pN2={res.p_n2} />
              </div>
              <AlignmentView a={res} model="huanuco_canonico" />
            </>
          )}
        </div>
      </div>
    </div>
  );
}
