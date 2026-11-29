"use client";

import { ChevronDown } from "lucide-react";
import { useState } from "react";

/** Sección desplegable: muestra un resumen y guarda el detalle para quien lo pida. */
export function Collapsible({ title, icon, summary, children, defaultOpen = false, className = "", badge }: {
  title: React.ReactNode; icon?: React.ReactNode; summary?: React.ReactNode; children: React.ReactNode;
  defaultOpen?: boolean; className?: string; badge?: React.ReactNode;
}) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <section className={`panel overflow-hidden ${className}`}>
      <button type="button" onClick={() => setOpen(!open)} aria-expanded={open}
        className="flex w-full items-center gap-3 px-5 py-4 text-left transition hover:bg-[var(--tint)]">
        {icon && <span className="icon-badge !h-8 !w-8 shrink-0">{icon}</span>}
        <span className="min-w-0 flex-1">
          <span className="flex flex-wrap items-center gap-2 font-semibold">{title}{badge}</span>
          {summary && <span className="mt-0.5 block text-xs text-muted">{summary}</span>}
        </span>
        <span className="text-xs text-faint">{open ? "ocultar" : "ver"}</span>
        <ChevronDown size={18} className="shrink-0 text-muted transition-transform duration-300" style={{ transform: open ? "rotate(180deg)" : undefined }} />
      </button>
      <div className="grid transition-all duration-300 ease-out" style={{ gridTemplateRows: open ? "1fr" : "0fr" }}>
        <div className="min-h-0 overflow-hidden">
          <div className="border-t border-line px-5 py-4">{children}</div>
        </div>
      </div>
    </section>
  );
}

/** Pestañas simples con indicador animado. */
export function Tabs<T extends string>({ tabs, value, onChange }: {
  tabs: { id: T; label: string; icon?: React.ReactNode; badge?: React.ReactNode }[]; value: T; onChange: (v: T) => void;
}) {
  return (
    <div role="tablist" className="inline-flex flex-wrap gap-1 rounded-full p-1" style={{ background: "var(--inset)", border: "1px solid var(--border)" }}>
      {tabs.map((t) => (
        <button key={t.id} role="tab" aria-selected={value === t.id} onClick={() => onChange(t.id)}
          className="flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-sm transition"
          style={{ background: value === t.id ? "color-mix(in oklab, var(--cochinilla) 22%, var(--surface))" : undefined, color: value === t.id ? "var(--fg)" : "var(--muted)" }}>
          {t.icon}{t.label}{t.badge}
        </button>
      ))}
    </div>
  );
}
