import Link from "next/link";
import { Doc } from "@/components/doc";
import { SectionTitle, Stat } from "@/components/ui";
import { Collapsible } from "@/components/collapsible";
import { FileText, GitCompare } from "lucide-react";
import { CheckCircle2, Gauge, Shuffle, ShieldCheck } from "lucide-react";

export default function Validacion() {
  return (
    <div>
      <SectionTitle icon={<ShieldCheck size={14} />} kicker="Nivel 3 · validación, controles e incertidumbre" title="¿Regularidad verificable o coincidencia?">
        Tres familias de pruebas: controles positivos (el detector encuentra Huánuco cuando está), calibración del modelo nulo (no inventa señal)
        y sensibilidad a los pesos. Puedes repetir los controles en el <Link href="/laboratorio" className="underline">laboratorio</Link> y la
        sensibilidad en <Link href="/pesos" className="underline">pesos</Link>.
      </SectionTitle>
      <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Stat icon={<CheckCircle2 size={15} />} label="Controles positivos" value="6 / 6" hint="detectados con p ≤ 0,001 en N1 y N2" tone="var(--ch-exact)" />
        <Stat icon={<Gauge size={15} />} label="Falsos positivos N1" value="5,0 %" hint="con α = 0,05 en registros barajados (esperado 5 %)" tone="var(--ch-approx)" />
        <Stat icon={<Gauge size={15} />} label="Falsos positivos N2" value="3,3 %" hint="conservador; 0 % en registros sin señal" tone="var(--ch-indigo)" />
        <Stat icon={<Shuffle size={15} />} label="Estabilidad del top 5" value="7 / 7" hint="variantes de pesos con Jaccard = 1" tone="var(--fg)" />
      </div>
      <div className="space-y-4">
        <Collapsible defaultOpen icon={<FileText size={16} />} title="Informe de validación del motor"
          summary="Controles positivos sintéticos, calibración del modelo nulo con registros barajados y sensibilidad del top 5 a 7 variantes de pesos">
          <Doc bare file="validacion.md" sourcePath="results/motor/huanuco_canonico/validacion.md" />
        </Collapsible>
        <Collapsible icon={<GitCompare size={16} />} title="Contraste N1/N2 de los top 5 de cada método"
          summary="Los candidatos de la firma del plan y de Genome Engine sometidos a las mismas dos pruebas del motor">
          <Doc bare file="contraste_n2.md" sourcePath="results/motor/huanuco_canonico/contraste_n2.md" />
        </Collapsible>
      </div>
    </div>
  );
}
