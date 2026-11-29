"use client";

import { RotateCcw } from "lucide-react";
import { DEFAULT_WEIGHTS, type Weights } from "@/lib/api";
import { Slider } from "./ui";

export function WeightsPanel({ w, onChange, compact }: { w: Weights; onChange: (w: Weights) => void; compact?: boolean }) {
  const set = (k: keyof Weights) => (v: number) => onChange({ ...w, [k]: v });
  return (
    <div className={compact ? "space-y-3" : "grid gap-4 sm:grid-cols-2 lg:grid-cols-4"}>
      <Slider label="Valor exacto" value={w.exact} min={0} max={6} step={0.5} onChange={set("exact")} />
      <Slider label="Valor aproximado" value={w.approx} min={0} max={3} step={0.25} onChange={set("approx")} />
      <Slider label="Par igual adyacente" value={w.pair} min={0} max={4} step={0.5} onChange={set("pair")} />
      <Slider label="Relación de color" value={w.color} min={0} max={2} step={0.25} onChange={set("color")} />
      <Slider label="Límite de grupo" value={w.boundary} min={0} max={3} step={0.25} onChange={set("boundary")} />
      <Slider label="Tolerancia relativa" value={w.tol} min={0} max={0.5} step={0.05} onChange={set("tol")} />
      <Slider label="Costo por salto" value={w.skip} min={0.5} max={5} step={0.5} onChange={set("skip")} />
      <div className="flex items-end">
        <button className="btn w-full justify-center" onClick={() => onChange(DEFAULT_WEIGHTS)}><RotateCcw size={14} /> Pesos publicados</button>
      </div>
    </div>
  );
}
