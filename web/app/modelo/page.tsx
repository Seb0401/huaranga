"use client";

import { useState } from "react";
import models from "@/lib/models.json";
import { HeroQuipu } from "@/components/hero-quipu";
import { SectionTitle } from "@/components/ui";
import { BookOpen, ListTree, Rows3, Tags, TriangleAlert } from "lucide-react";
import { Collapsible } from "@/components/collapsible";
import { BLOCK_COLOR } from "@/lib/colors";
import type { ModelInfo } from "@/lib/api";

const M = models as Record<string, ModelInfo>;

export default function Modelo() {
  const [name, setName] = useState("huanuco_canonico");
  const m = M[name];
  const blocks: { block: string; n: number; sum: number }[] = [];
  m.cords.forEach((c) => {
    const last = blocks[blocks.length - 1];
    if (last && last.block === c.block) { last.n++; last.sum += c.value; } else blocks.push({ block: c.block, n: 1, sum: c.value });
  });
  const cats: { cat: string; n: number; sum: number }[] = [];
  m.cords.forEach((c) => {
    const last = cats[cats.length - 1];
    if (last && last.cat === c.category) { last.n++; last.sum += c.value; } else cats.push({ cat: c.category, n: 1, sum: c.value });
  });
  return (
    <div>
      <SectionTitle icon={<BookOpen size={14} />} kicker="Modelo etnohistórico de referencia · A. Rojas" title="El Quipu de Huánuco como quipu consulta">
        La visita de Huánuco (1549) declara un reparto de 4 huarangas (4.000 tributarios) entre servicios estatales y locales.
        Transcribimos la reconstrucción en 23 colgantes y la usamos como consulta: buscamos su <em>forma</em> (proporciones, pares iguales,
        bloques de color y límites de grupo), no sus números exactos.
      </SectionTitle>

      <div className="mb-4 flex flex-wrap gap-2">
        {Object.entries(M).map(([k, v]) => (
          <button key={k} className={`btn ${k === name ? "btn-primary" : ""}`} onClick={() => setName(k)}>{v.title.split("—")[1]?.trim() ?? v.title}</button>
        ))}
      </div>

      <div className="panel weave p-5">
        <HeroQuipu key={name} cords={m.cords} spacing={26} />
        <div className="mt-3 flex flex-wrap gap-3 text-xs text-muted">
          {Object.entries(m.block_titles).map(([b, t]) => (
            <span key={b} className="inline-flex items-center gap-1.5"><span className="inline-block h-2 w-4 rounded" style={{ background: BLOCK_COLOR[b] }} />{b} · {t}</span>
          ))}
        </div>
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <div className="panel p-5">
          <h3 className="display text-lg font-semibold">Bloques</h3>
          <table className="table mt-3"><thead><tr><th>Bloque</th><th>Cuerdas</th><th>Suma</th></tr></thead>
            <tbody>{blocks.map((b, i) => <tr key={i}><td><span className="inline-block h-2 w-3 rounded mr-2" style={{ background: BLOCK_COLOR[b.block] }} />{m.block_titles[b.block]}</td><td className="mono">{b.n}</td><td className="mono">{b.sum}</td></tr>)}
              <tr><td className="font-semibold">Total dibujado</td><td className="mono">{m.cords.length}</td><td className="mono font-semibold">{m.total}</td></tr></tbody></table>
        </div>
        <div className="panel p-5">
          <h3 className="display text-lg font-semibold">Firma que busca el motor</h3>
          <ul className="mt-3 space-y-2 text-sm text-muted">
            <li><strong className="text-fg">Valores a escala decimal:</strong> el reparto puede estar en huarangas (1:1), pachacas (1/10), chunkas (1/100) o ×10. Se prueba cada escala.</li>
            <li><strong className="text-fg">Pares iguales adyacentes</strong> (400·400, 150·150, 200·200, 40·40, 500·500): relación invariante a la escala.</li>
            <li><strong className="text-fg">Relación de color</strong> con la cuerda anterior (igual/distinto), no el nombre del color.</li>
            <li><strong className="text-fg">Límites de grupo</strong> que coinciden con los bloques del modelo.</li>
            <li><strong className="text-fg">Vacío ≠ cero:</strong> una cuerda sin nudos nunca suma ni resta.</li>
          </ul>
          {m.notes.map((n) => <p key={n} className="mt-3 flex items-start gap-2 rounded-lg p-2 text-xs" style={{ background: "var(--inset)", color: "var(--warn)" }}><TriangleAlert size={13} className="mt-0.5 shrink-0" />{n}</p>)}
        </div>
      </div>

      <div className="mt-6 space-y-4">
        <Collapsible icon={<Tags size={16} />} title="Categorías de servicio" summary={`${cats.length} categorías: quién servía y cuántos tributarios sumaba cada grupo`}>
          <table className="table mt-3"><thead><tr><th>Categoría</th><th>Cuerdas</th><th>Suma</th></tr></thead>
            <tbody>{cats.map((c, i) => <tr key={i}><td>{c.cat}</td><td className="mono">{c.n}</td><td className="mono">{c.sum}</td></tr>)}</tbody></table>
        </Collapsible>
        <Collapsible icon={<Rows3 size={16} />} title={`Las ${m.cords.length} cuerdas, una por una`} summary="Servicio, categoría, bloque, valor, color y subsidiarias de cada colgante">
          <div className="mt-3 max-h-[480px] overflow-auto">
          <table className="table"><thead><tr><th>#</th><th>Servicio</th><th>Categoría</th><th>Bloque</th><th>Valor</th><th>Color</th><th>Subsidiarias</th></tr></thead>
            <tbody>{m.cords.map((c, i) => (
              <tr key={i}><td className="mono text-faint">{i + 1}</td><td>{c.service}</td><td className="text-muted">{c.category}</td>
                <td><span className="chip" style={{ borderColor: BLOCK_COLOR[c.block] }}>{c.block}</span></td><td className="mono">{c.value}</td><td className="mono">{c.color}</td>
                <td className="text-xs text-muted">{c.subsidiaries.map((s) => `${s.service} (${s.value})`).join(", ") || "—"}</td></tr>
            ))}</tbody></table>
        </div>
        </Collapsible>
      </div>
    </div>
  );
}
