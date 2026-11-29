import Link from "next/link";
import { Doc } from "@/components/doc";
import { SectionTitle } from "@/components/ui";
import { META, CORPUS } from "@/lib/data";

const FUNNEL = [
  { n: 600, t: "Entradas QU", d: "Open Quipu, edición Medium · 52.706 cuerdas" },
  { n: 588, t: "Fichas con cuerdas", d: "unidad (quipu_id, record_index): nunca se mezclan fichas KH" },
  { n: 575, t: "Evaluadas", d: "≥ 4 colgantes de nivel 1, en recorded_order" },
  { n: 24, t: "p N1 ≤ 0,01", d: "≈ 6 esperadas por azar" },
  { n: 5, t: "Pasan N1 y N2", d: "candidatos priorizados" },
];

export default function Corpus() {
  return (
    <div>
      <SectionTitle kicker="Entregable · uso del corpus" title="¿Cómo usamos la base de datos de quipus?">
        Evaluamos <strong>todo</strong> el corpus Medium sin elegir quipus a mano. El corpus no se redistribuye: el código y esta web lo
        descargan de su fuente pública y verifican su huella SHA-256 antes de calcular.
      </SectionTitle>

      <div className="panel weave p-6">
        <div className="grid gap-3 md:grid-cols-5">
          {FUNNEL.map((f, i) => (
            <div key={f.t} className={`panel-flat p-4 rise rise-${Math.min(4, i)}`} style={{ borderColor: i === FUNNEL.length - 1 ? "var(--jade)" : undefined }}>
              <div className="display text-4xl font-semibold" style={{ color: i === FUNNEL.length - 1 ? "var(--jade)" : i >= 3 ? "var(--ocre)" : "var(--fg)" }}>{f.n}</div>
              <div className="mt-1 font-semibold">{f.t}</div>
              <div className="text-xs text-muted">{f.d}</div>
            </div>
          ))}
        </div>
        <div className="mt-6 grid gap-4 text-sm md:grid-cols-3">
          <div className="panel-flat p-4"><div className="kicker">Tablas</div><p className="mt-1 text-muted"><span className="mono">quipu</span> (alias, museo, procedencia) y <span className="mono">cord</span>: <span className="mono">recorded_order</span>, <span className="mono">total_value</span>, <span className="mono">value_status</span>, <span className="mono">color_pattern</span>, <span className="mono">okr_level</span>, <span className="mono">parent_cord_id</span>, <span className="mono">okr_group_id</span>.</p></div>
          <div className="panel-flat p-4"><div className="kicker">Vacío ≠ cero</div><p className="mt-1 text-muted">16.811 cuerdas <span className="mono">no_knots</span> (+134 omitidas o inválidas) quedan sin dato: no suman ni restan y se mantienen fijas en las permutaciones.</p></div>
          <div className="panel-flat p-4"><div className="kicker">Trazabilidad</div><p className="mt-1 text-muted">SHA-256 <span className="mono break-all">{META.db_sha256}</span> · <a className="underline" href={CORPUS} target="_blank" rel="noreferrer">github.com/open-quipu/quipus</a> · semilla {META.seed}.</p></div>
        </div>
        <div className="mt-4 text-sm"><Link className="btn" href="/ranking">Ver los 575 registros evaluados →</Link></div>
      </div>

      <div className="mt-6"><Doc file="uso-del-corpus.md" sourcePath="docs/motor/uso-del-corpus.md" /></div>
    </div>
  );
}
