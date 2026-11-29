"use client";

import { useState } from "react";
import { BookOpen, Equal, Layers, Link2, Palette, Ruler, Rows3, Scale, Split, Tags, TriangleAlert } from "lucide-react";
import models from "@/lib/models.json";
import { QuipuSvg } from "@/components/quipu";
import { SectionTitle } from "@/components/ui";
import { Collapsible, Tabs } from "@/components/collapsible";
import { BLOCK_COLOR } from "@/lib/colors";
import type { ModelInfo } from "@/lib/api";

const M = models as Record<string, ModelInfo>;
const SCALES = [
  { id: "1", div: 1, label: "Huaranga 1:1" },
  { id: "10", div: 10, label: "Pachaca ÷10" },
  { id: "100", div: 100, label: "Chunka ÷100" },
] as const;
type Focus = "none" | "pairs" | "color" | "blocks";

export default function Modelo() {
  const [name, setName] = useState("huanuco_canonico");
  const [scale, setScale] = useState<"1" | "10" | "100">("1");
  const [focus, setFocus] = useState<Focus>("none");
  const [hover, setHover] = useState<number | null>(null);
  const m = M[name];
  const div = SCALES.find((s) => s.id === scale)!.div;

  const blocks: { block: string; n: number; sum: number }[] = [];
  m.cords.forEach((c) => {
    const last = blocks[blocks.length - 1];
    if (last && last.block === c.block) { last.n++; last.sum += c.value; } else blocks.push({ block: c.block, n: 1, sum: c.value });
  });
  const cats: { cat: string; n: number; sum: number; block: string }[] = [];
  m.cords.forEach((c) => {
    const last = cats[cats.length - 1];
    if (last && last.cat === c.category) { last.n++; last.sum += c.value; } else cats.push({ cat: c.category, n: 1, sum: c.value, block: c.block });
  });
  const pairIdx = new Set<number>();
  let nPairs = 0;
  m.cords.forEach((c, i) => { if (i > 0 && m.cords[i - 1].value === c.value) { pairIdx.add(i); pairIdx.add(i - 1); nPairs++; } });
  const colorSame = new Set<number>();
  m.cords.forEach((c, i) => { if (i > 0 && m.cords[i - 1].color === c.color) { colorSame.add(i); colorSame.add(i - 1); } });
  const dimOf = (i: number) => focus === "pairs" ? !pairIdx.has(i) : focus === "color" ? !colorSame.has(i) : false;
  const hc = hover !== null ? m.cords[hover] : null;

  return (
    <div className="space-y-6">
      <SectionTitle icon={<BookOpen size={14} />} kicker="Modelo etnohistórico de referencia · A. Rojas" title="El Quipu de Huánuco como quipu consulta">
        La visita de Huánuco (1549) declara un reparto de 4 huarangas (4.000 tributarios) entre servicios estatales y locales. Buscamos su
        <em> forma</em> (proporciones, pares iguales, bloques de color y límites de grupo), no sus números exactos.
      </SectionTitle>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {[
          { i: <Rows3 size={15} />, l: "Colgantes", v: m.cords.length, h: `${m.cords.reduce((a, c) => a + c.subsidiaries.length, 0)} subsidiarias`, t: "var(--fg)" },
          { i: <Layers size={15} />, l: "Bloques", v: blocks.length, h: Object.values(m.block_titles).join(" · "), t: "var(--ch-indigo)" },
          { i: <Equal size={15} />, l: "Pares iguales", v: nPairs, h: "relación que no cambia con la escala", t: "var(--ch-approx)" },
          { i: <Scale size={15} />, l: "Total dibujado", v: m.total.toLocaleString("es-PE"), h: "declarado: 4.000 = 4 huarangas", t: "var(--ch-exact)" },
        ].map((x) => (
          <div key={x.l} className="panel-flat glow-card p-4" style={{ ["--tone" as string]: x.t }}>
            <div className="flex items-start justify-between"><div className="text-[11px] uppercase tracking-wider text-muted">{x.l}</div><span className="icon-badge !h-8 !w-8">{x.i}</span></div>
            <div className="display mt-1 text-3xl font-semibold" style={{ color: x.t }}>{x.v}</div>
            <div className="mt-1 truncate text-xs text-faint" title={x.h}>{x.h}</div>
          </div>
        ))}
      </div>

      <div className="panel overflow-hidden">
        <div className="flex flex-wrap items-center gap-3 border-b border-line p-4">
          <Tabs value={name} onChange={(v) => { setName(v); setHover(null); }}
            tabs={Object.entries(M).map(([k, v]) => ({ id: k, label: (v.title.split("—")[1] ?? v.title).trim().replace(/\s*\(.*\)/, "") }))} />
          <div className="ml-auto flex flex-wrap items-center gap-2">
            <span className="flex items-center gap-1 text-xs text-muted"><Ruler size={13} /> Escala</span>
            <Tabs value={scale} onChange={setScale} tabs={SCALES.map((s) => ({ id: s.id, label: s.label }))} />
          </div>
        </div>
        <div className="grid lg:grid-cols-[1fr_300px]">
          <div className="weave min-w-0 p-4">
            <div className="mb-2 flex flex-wrap items-center gap-2 text-xs">
              <span className="text-muted">Resaltar:</span>
              {([["none", "Nada", null], ["pairs", "Pares iguales", <Link2 key="a" size={12} />], ["color", "Color repetido", <Palette key="b" size={12} />], ["blocks", "Bloques", <Split key="c" size={12} />]] as const).map(([id, l, ic]) => (
                <button key={id} onClick={() => setFocus(id)} className="chip transition" style={{ background: focus === id ? "color-mix(in oklab, var(--cochinilla) 22%, transparent)" : undefined, borderColor: focus === id ? "var(--cochinilla)" : undefined }}>{ic}{l}</button>
              ))}
            </div>
            <div className="overflow-x-auto">
              <QuipuSvg key={`${name}-${scale}`} spacing={26} height={250} showKinds={false} onHover={setHover}
                cords={m.cords.map((c, i) => ({
                  value: Math.round(c.value / div), color: c.color, label: c.service, dim: dimOf(i),
                  band: focus === "blocks" || focus === "none" ? BLOCK_COLOR[c.block] : undefined,
                  groupStart: i > 0 && m.cords[i - 1].block !== c.block, tag: String(i + 1), children: c.subsidiaries.length,
                }))} />
            </div>
            <div className="mt-1 flex gap-2 px-6">
              {blocks.map((b, k) => (
                <div key={k} className="min-w-0 text-center" style={{ flex: b.n }}>
                  <div className="h-2 rounded-b-md border-x-2 border-b-2" style={{ borderColor: BLOCK_COLOR[b.block] }} />
                  <div className="mt-1 truncate text-[11px] font-semibold" style={{ color: BLOCK_COLOR[b.block] }}>{m.block_titles[b.block]}</div>
                  <div className="mono text-[11px] text-faint">{Math.round(b.sum / div).toLocaleString("es-PE")}</div>
                </div>
              ))}
            </div>
          </div>
          <aside className="border-line p-5 lg:border-l" style={{ background: "var(--inset)" }}>
            {hc ? (
              <div className="fade space-y-3" key={hover}>
                <div className="flex flex-wrap items-center gap-2"><span className="chip mono">#{(hover ?? 0) + 1}</span><span className="chip" style={{ borderColor: BLOCK_COLOR[hc.block] }}>{m.block_titles[hc.block]}</span></div>
                <div className="display text-2xl font-semibold leading-tight">{hc.service}</div>
                <div className="text-sm text-muted">{hc.category}</div>
                <div className="grid grid-cols-2 gap-2 text-center">
                  <div className="panel-flat p-2"><div className="mono text-xl text-ocre">{Math.round(hc.value / div)}</div><div className="text-[11px] text-faint">nudos a esta escala</div></div>
                  <div className="panel-flat p-2"><div className="mono text-xl">{hc.value}</div><div className="text-[11px] text-faint">tributarios</div></div>
                </div>
                <div className="text-xs text-muted">Color <span className="mono text-fg">{hc.color}</span>{hc.subsidiaries.length > 0 && <> · subsidiaria: {hc.subsidiaries.map((s) => `${s.service} (${s.value})`).join(", ")}</>}</div>
              </div>
            ) : (
              <div className="space-y-3 text-sm text-muted">
                <div className="font-semibold text-fg">Explora el modelo</div>
                <p>Pasa el cursor por una cuerda para ver el servicio que registra.</p>
                <p>Cambia la <strong className="text-fg">escala</strong>: en pachacas el reparto usa diez veces menos nudos, pero conserva su forma. Por eso el motor prueba 1:1, 1/10, 1/100 y ×10.</p>
                <p className="text-xs text-faint">Nudos simples: centenas y decenas · nudo largo: unidades.</p>
              </div>
            )}
          </aside>
        </div>
      </div>

      <div className="panel p-5">
        <div className="mb-1 flex items-center gap-2 font-semibold"><Tags size={16} className="text-ocre" /> Cómo se reparten las {m.total.toLocaleString("es-PE")} personas</div>
        <p className="mb-4 text-xs text-faint">Cada segmento es una categoría de servicio; su ancho es proporcional a la suma. Esa proporción es lo que el motor busca en otros quipus.</p>
        <div className="flex h-14 gap-[2px] overflow-hidden rounded-xl">
          {cats.map((c, i) => (
            <div key={i} className="relative flex min-w-0 items-end p-1.5 transition hover:brightness-125"
              style={{ flex: c.sum, background: `color-mix(in oklab, ${BLOCK_COLOR[c.block]} ${55 + (i % 3) * 15}%, var(--surface))` }}
              title={`${c.cat}: ${c.sum} (${((c.sum / m.total) * 100).toFixed(1)} %)`}>
              <span className="truncate text-[10px] font-semibold" style={{ color: "#fff8ee" }}>{c.sum}</span>
            </div>
          ))}
        </div>
        <div className="mt-3 grid gap-x-6 gap-y-1.5 text-xs sm:grid-cols-2 lg:grid-cols-3">
          {cats.map((c, i) => (
            <div key={i} className="flex items-center gap-2">
              <span className="h-2.5 w-2.5 shrink-0 rounded-sm" style={{ background: BLOCK_COLOR[c.block] }} />
              <span className="truncate text-muted">{c.cat}</span>
              <span className="mono ml-auto">{((c.sum / m.total) * 100).toFixed(1)} %</span>
            </div>
          ))}
        </div>
      </div>

      <div>
        <div className="kicker mb-3">La firma que busca el motor</div>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {[
            { i: <Ruler size={17} />, t: "Valores a escala", d: "Huarangas, pachacas, chunkas o ×10: se prueba cada escala.", tone: "var(--ch-approx)" },
            { i: <Link2 size={17} />, t: "Pares iguales", d: "400·400, 150·150, 200·200, 40·40, 500·500.", tone: "var(--ch-exact)" },
            { i: <Palette size={17} />, t: "Relación de color", d: "¿Igual o distinto a la cuerda anterior? No el nombre del color.", tone: "var(--ch-indigo)" },
            { i: <Split size={17} />, t: "Límites de grupo", d: "Coinciden con los bloques del modelo.", tone: "var(--cochinilla)" },
            { i: <Equal size={17} />, t: "Vacío ≠ cero", d: "Una cuerda sin nudos nunca suma ni resta.", tone: "var(--fg)" },
          ].map((f) => (
            <div key={f.t} className="panel glow-card p-4" style={{ ["--tone" as string]: f.tone }}>
              <span className="icon-badge">{f.i}</span>
              <div className="mt-2 font-semibold">{f.t}</div>
              <p className="mt-1 text-xs text-muted">{f.d}</p>
            </div>
          ))}
        </div>
        {m.notes.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2">
            {m.notes.map((n) => <p key={n} className="flex items-start gap-2 rounded-lg px-3 py-2 text-xs" style={{ background: "var(--inset)", color: "var(--warn)" }}><TriangleAlert size={13} className="mt-0.5 shrink-0" />{n}</p>)}
          </div>
        )}
      </div>

      <Collapsible icon={<Rows3 size={16} />} title={`Las ${m.cords.length} cuerdas, una por una`} summary="Servicio, categoría, bloque, valor, color y subsidiarias de cada colgante">
        <div className="max-h-[480px] overflow-auto">
          <table className="table"><thead><tr><th>#</th><th>Servicio</th><th>Categoría</th><th>Bloque</th><th>Valor</th><th>Color</th><th>Subsidiarias</th></tr></thead>
            <tbody>{m.cords.map((c, i) => (
              <tr key={i}><td className="mono text-faint">{i + 1}</td><td>{c.service}</td><td className="text-muted">{c.category}</td>
                <td><span className="chip" style={{ borderColor: BLOCK_COLOR[c.block] }}>{c.block}</span></td><td className="mono">{c.value}</td><td className="mono">{c.color}</td>
                <td className="text-xs text-muted">{c.subsidiaries.map((s) => `${s.service} (${s.value})`).join(", ") || "—"}</td></tr>
            ))}</tbody></table>
        </div>
      </Collapsible>
    </div>
  );
}
