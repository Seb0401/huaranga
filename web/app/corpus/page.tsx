import Link from "next/link";
import { Doc } from "@/components/doc";
import { SectionTitle } from "@/components/ui";
import { Funnel } from "@/components/charts";
import { Collapsible } from "@/components/collapsible";
import { FileText } from "lucide-react";
import { Database, Fingerprint, Table2, CircleSlash } from "lucide-react";
import { META, CORPUS } from "@/lib/data";

export default function Corpus() {
  return (
    <div>
      <SectionTitle icon={<Database size={14} />} kicker="Entregable · uso del corpus" title="¿Cómo usamos la base de datos de quipus?">
        Evaluamos <strong>todo</strong> el corpus Medium sin elegir quipus a mano. El corpus no se redistribuye: el código y esta web lo
        descargan de su fuente pública y verifican su huella SHA-256 antes de calcular.
      </SectionTitle>

      <div className="panel weave p-6">
        <Funnel steps={[
          { n: 600, label: "Entradas QU", hint: "Open Quipu, edición Medium · 52.706 cuerdas", tone: "var(--ch-indigo)" },
          { n: 588, label: "Fichas con cuerdas", hint: "unidad (quipu_id, record_index): no se mezclan fichas KH", tone: "var(--ch-indigo)" },
          { n: 575, label: "Evaluadas: todo el corpus", hint: "≥ 4 colgantes de nivel 1 en recorded_order · sin selección manual", tone: "var(--ch-indigo)" },
          { n: 24, label: "p N1 ≤ 0,01", hint: "≈ 6 esperadas por azar", tone: "var(--ch-approx)" },
          { n: 5, label: "Pasan N1 y N2", hint: "candidatos priorizados para el arqueólogo", tone: "var(--ch-exact)" },
        ]} />
        <div className="mt-6 grid gap-4 text-sm md:grid-cols-3">
          <div className="panel-flat p-4"><div className="kicker flex items-center gap-2"><Table2 size={14} /> Tablas</div><p className="mt-1 text-muted"><span className="mono">quipu</span> (alias, museo, procedencia) y <span className="mono">cord</span>: <span className="mono">recorded_order</span>, <span className="mono">total_value</span>, <span className="mono">value_status</span>, <span className="mono">color_pattern</span>, <span className="mono">okr_level</span>, <span className="mono">parent_cord_id</span>, <span className="mono">okr_group_id</span>.</p></div>
          <div className="panel-flat p-4"><div className="kicker flex items-center gap-2"><CircleSlash size={14} /> Vacío ≠ cero</div><p className="mt-1 text-muted">16.811 cuerdas <span className="mono">no_knots</span> (+134 omitidas o inválidas) quedan sin dato: no suman ni restan y se mantienen fijas en las permutaciones.</p></div>
          <div className="panel-flat p-4"><div className="kicker flex items-center gap-2"><Fingerprint size={14} /> Trazabilidad</div><p className="mt-1 text-muted">SHA-256 <span className="mono break-all">{META.db_sha256}</span> · <a className="underline" href={CORPUS} target="_blank" rel="noreferrer">github.com/open-quipu/quipus</a> · semilla {META.seed}.</p></div>
        </div>
        <div className="mt-4 text-sm"><Link className="btn" href="/ranking">Ver los 575 registros evaluados →</Link></div>
      </div>

      <div className="mt-6"><Collapsible icon={<FileText size={16} />} title="Documento completo de uso del corpus"
        summary="Qué datos usamos, cómo filtramos, qué evidencias obtuvimos y los límites de la inferencia (entregable n.º 5)">
        <Doc bare file="uso-del-corpus.md" sourcePath="docs/motor/uso-del-corpus.md" />
      </Collapsible></div>
    </div>
  );
}
