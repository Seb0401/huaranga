import Link from "next/link";
import { Doc } from "@/components/doc";
import { SectionTitle } from "@/components/ui";

export default function Validacion() {
  return (
    <div>
      <SectionTitle kicker="Nivel 3 · validación, controles e incertidumbre" title="¿Regularidad verificable o coincidencia?">
        Tres familias de pruebas: controles positivos (el detector encuentra Huánuco cuando está), calibración del modelo nulo (no inventa señal)
        y sensibilidad a los pesos. Puedes repetir los controles en el <Link href="/laboratorio" className="underline">laboratorio</Link> y la
        sensibilidad en <Link href="/pesos" className="underline">pesos</Link>.
      </SectionTitle>
      <div className="grid gap-6 lg:grid-cols-2">
        <Doc file="validacion.md" sourcePath="results/motor/huanuco_canonico/validacion.md" />
        <Doc file="contraste_n2.md" sourcePath="results/motor/huanuco_canonico/contraste_n2.md" />
      </div>
    </div>
  );
}
