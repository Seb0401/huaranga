"use client";

import { useState } from "react";
import { QuipuSvg } from "./quipu";
import { BLOCK_COLOR } from "@/lib/colors";

type C = { value: number; color: string; block: string; service: string; category?: string };

export function HeroQuipu({ cords, spacing = 22 }: { cords: C[]; spacing?: number }) {
  const [hover, setHover] = useState<number | null>(null);
  const c = hover !== null ? cords[hover] : null;
  return (
    <div>
      <div className="overflow-x-auto">
        <QuipuSvg
          className="mx-auto"
          spacing={spacing}
          height={240}
          showKinds={false}
          onHover={setHover}
          cords={cords.map((x, i) => ({
            value: x.value, color: x.color, label: x.service, band: BLOCK_COLOR[x.block],
            groupStart: i > 0 && cords[i - 1].block !== x.block, tag: String(i + 1),
          }))}
        />
      </div>
      <div className="mt-2 min-h-[3.2rem] rounded-xl px-3 py-2 text-sm" style={{ background: "var(--inset)" }}>
        {c ? (
          <div className="flex flex-wrap items-baseline gap-x-3">
            <span className="font-semibold">{c.service}</span>
            <span className="mono text-ocre">{c.value}</span>
            <span className="text-muted">{c.category}</span>
            <span className="chip mono">{c.color}</span>
          </div>
        ) : (
          <span className="text-faint">Pasa el cursor por una cuerda: cada una registra un servicio de la visita de 1549. Nudos agrupados por centenas y decenas; el nudo largo, unidades.</span>
        )}
      </div>
    </div>
  );
}
