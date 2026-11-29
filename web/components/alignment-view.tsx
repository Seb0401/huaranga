"use client";

import { Check, CircleSlash, Link2, Waves, X } from "lucide-react";
import type { AlignResult } from "@/lib/api";
import models from "@/lib/models.json";
import { AlignmentRibbon, KindLegend } from "./quipu";
import { BLOCK_COLOR, KIND_COLOR, KIND_LABEL } from "@/lib/colors";
import { Collapsible } from "./collapsible";

type MC = { service: string; block: string; value: number; color: string };
const KIND_ICON: Record<string, React.ReactNode> = {
  exact: <Check size={12} />, approx: <Waves size={12} />, mismatch: <X size={12} />, missing: <CircleSlash size={12} />,
};

export function AlignmentView({ a, model }: { a: AlignResult; model: string }) {
  const mcords = (models as Record<string, { cords: MC[] }>)[model].cords;
  return (
    <div className="space-y-4">
      <div className="panel weave p-4">
        <div className="mb-2 flex flex-wrap items-center justify-between gap-2 text-xs text-muted">
          <span>{a.key} · colgantes #{a.window[0] + 1}–#{a.window[1]} de {a.n_pendants} · valores leídos a escala <strong className="text-ocre">{a.scale_label}</strong></span>
          <KindLegend />
        </div>
        <div className="overflow-x-auto">
          <AlignmentRibbon model={mcords} pendants={a.pendants} matches={a.matches} blockColor={BLOCK_COLOR} />
        </div>
      </div>

      <Collapsible icon={<Link2 size={16} />} title="Evidencia cuerda por cuerda" badge={<span className="chip">{a.matches.length} emparejamientos</span>}
        summary={`${a.exact} exactas · ${a.approx} aproximadas · ${a.mismatch} distintas · ${a.missing} sin dato · servicio, valor, escala y color de cada par`}>
        <div className="max-h-[440px] overflow-auto rounded-xl border border-line">
          <table className="table">
            <thead><tr><th>Servicio del modelo</th><th>Modelo</th><th></th><th>Cuerda</th><th>Valor → escalado</th><th>Color</th><th>Resultado</th></tr></thead>
            <tbody>
              {a.matches.map((m, k) => {
                const diff = m.scaled_value !== null ? Math.min(1, Math.abs(m.scaled_value - m.model_value) / m.model_value) : null;
                return (
                  <tr key={k}>
                    <td>
                      <div className="flex items-center gap-2">
                        <span className="h-8 w-1 rounded-full" style={{ background: BLOCK_COLOR[m.block] }} />
                        <div>{m.service}<div className="text-xs text-faint">{m.category}</div></div>
                      </div>
                    </td>
                    <td className="mono text-ocre">{m.model_value}</td>
                    <td className="w-24">
                      {diff !== null && (
                        <div className="h-1.5 rounded-full" style={{ background: "var(--ch-grid)" }} title={`Diferencia relativa ${(diff * 100).toFixed(0)} %`}>
                          <div className="h-full rounded-full" style={{ width: `${(1 - diff) * 100}%`, background: KIND_COLOR[m.kind] }} />
                        </div>
                      )}
                    </td>
                    <td className="mono">#{m.corpus_order}</td>
                    <td className="mono">{m.corpus_value ?? <span className="text-faint">∅ sin dato</span>}{m.scaled_value !== null && <span className="text-muted"> → {m.scaled_value}</span>}</td>
                    <td className="mono text-xs">{m.corpus_color ?? "—"}</td>
                    <td>
                      <span className="chip" style={{ color: KIND_COLOR[m.kind], borderColor: KIND_COLOR[m.kind] }}>{KIND_ICON[m.kind]} {KIND_LABEL[m.kind]}</span>
                      {m.pair && <span className="chip ml-1">par</span>}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </Collapsible>
    </div>
  );
}
