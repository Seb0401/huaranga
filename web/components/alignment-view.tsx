"use client";

import { useState } from "react";
import type { AlignResult } from "@/lib/api";
import models from "@/lib/models.json";
import { QuipuSvg, KindLegend } from "./quipu";
import { BLOCK_COLOR, KIND_COLOR, KIND_LABEL } from "@/lib/colors";

type MC = { service: string; block: string; value: number; color: string };

export function AlignmentView({ a, model }: { a: AlignResult; model: string }) {
  const [hover, setHover] = useState<number | null>(null);
  const mcords = (models as Record<string, { cords: MC[] }>)[model].cords;
  const byJ = new Map(a.matches.map((m) => [m.j, m]));
  const byI = new Map(a.matches.map((m) => [m.i, m]));
  const hoveredMatch = hover !== null ? byJ.get(a.pendants[hover]?.j) : undefined;

  return (
    <div className="space-y-4">
      <div className="panel weave p-4">
        <div className="mb-1 flex flex-wrap items-center justify-between gap-2 text-xs text-muted">
          <span>Modelo de Huánuco (consulta) · cuerdas emparejadas resaltadas</span>
        </div>
        <div className="overflow-x-auto">
          <QuipuSvg height={200} spacing={22} showKinds animate={false}
            selected={hoveredMatch ? hoveredMatch.i : null}
            cords={mcords.map((c, i) => ({
              value: c.value, color: c.color, label: c.service, band: BLOCK_COLOR[c.block],
              groupStart: i > 0 && mcords[i - 1].block !== c.block, kind: byI.get(i)?.kind, dim: !byI.has(i), tag: String(i + 1),
            }))} />
        </div>
        <div className="my-2 h-px" style={{ background: "var(--border)" }} />
        <div className="mb-1 text-xs text-muted">
          {a.key} · colgantes #{a.window[0] + 1}–#{a.window[1]} de {a.n_pendants} · valores leídos a escala <strong className="text-ocre">{a.scale_label}</strong>
        </div>
        <div className="overflow-x-auto">
          <QuipuSvg height={230} spacing={22} onHover={setHover}
            cords={a.pendants.map((p, k) => {
              const m = byJ.get(p.j);
              const prev = a.pendants[k - 1];
              return {
                value: p.value, color: p.color, kind: m?.kind, dim: !m, children: p.children,
                groupStart: k > 0 && p.group !== null && prev?.group !== null && p.group !== prev?.group,
                label: m ? `#${p.order ?? p.j + 1} ↔ ${m.service} (${m.model_value})` : `#${p.order ?? p.j + 1}`,
                tag: `#${p.order ?? p.j + 1}`,
              };
            })} />
        </div>
        <div className="mt-2 flex flex-wrap items-center justify-between gap-3">
          <KindLegend />
          <div className="min-h-[1.5rem] text-sm">
            {hoveredMatch ? (
              <span>
                <span className="mono">#{hoveredMatch.corpus_order}</span> = <span className="mono">{hoveredMatch.corpus_value ?? "∅"}</span>
                {hoveredMatch.scaled_value !== null && <> → <span className="mono">{hoveredMatch.scaled_value}</span></>} ↔{" "}
                <strong>{hoveredMatch.service}</strong> <span className="mono text-ocre">{hoveredMatch.model_value}</span>{" "}
                <span style={{ color: KIND_COLOR[hoveredMatch.kind] }}>{KIND_LABEL[hoveredMatch.kind]}</span>
                {hoveredMatch.pair && <span className="chip ml-2">par igual</span>}
              </span>
            ) : <span className="text-faint">Pasa el cursor por una cuerda del registro para ver con qué servicio se empareja.</span>}
          </div>
        </div>
      </div>

      <div className="panel p-4">
        <div className="mb-2 text-sm font-semibold">Evidencia cuerda por cuerda ({a.matches.length} emparejamientos)</div>
        <div className="max-h-[420px] overflow-auto rounded-xl border border-line">
          <table className="table">
            <thead><tr><th>Servicio del modelo</th><th>Bloque</th><th>Modelo</th><th>Cuerda</th><th>Valor</th><th>Escalado</th><th>Color</th><th>Tipo</th><th>Par</th></tr></thead>
            <tbody>
              {a.matches.map((m, k) => (
                <tr key={k}>
                  <td>{m.service}<div className="text-xs text-faint">{m.category}</div></td>
                  <td><span className="chip" style={{ borderColor: BLOCK_COLOR[m.block] }}>{m.block}</span></td>
                  <td className="mono">{m.model_value}</td>
                  <td className="mono">#{m.corpus_order}</td>
                  <td className="mono">{m.corpus_value ?? <span className="text-faint">∅ sin dato</span>}</td>
                  <td className="mono">{m.scaled_value ?? "—"}</td>
                  <td className="mono text-xs">{m.corpus_color ?? "—"}</td>
                  <td><span className="inline-flex items-center gap-1.5"><span className="h-2 w-2 rounded-full" style={{ background: KIND_COLOR[m.kind] }} />{KIND_LABEL[m.kind]}</span></td>
                  <td>{m.pair ? "✓" : ""}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
