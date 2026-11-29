import Link from "next/link";
import { ArrowRight, FlaskConical, ScanSearch, ShieldCheck } from "lucide-react";
import models from "@/lib/models.json";
import { STATS, TOP5, META, TIER_LABEL } from "@/lib/data";
import { HeroQuipu } from "@/components/hero-quipu";
import { CountUp } from "@/components/ui";

export default function Home() {
  const m = (models as Record<string, { cords: { value: number; color: string; block: string; service: string }[] }>).huanuco_canonico;
  return (
    <div className="space-y-16">
      {/* HERO */}
      <section className="grid items-center gap-10 lg:grid-cols-[1.05fr_1fr]">
        <div>
          <div className="kicker rise">Hackatón Global del Quipu 2026 · Nivel 2 principal · niveles 1 y 3</div>
          <h1 className="display rise rise-1 mt-4 text-4xl font-semibold leading-[1.05] sm:text-6xl">
            ¿Qué quipus del corpus <span style={{ color: "var(--cochinilla)" }}>registran como Huánuco</span>?
          </h1>
          <p className="rise rise-2 mt-5 max-w-xl text-lg text-muted">
            Usamos el reparto de 4 huarangas de la visita de 1549 como <strong className="text-fg">quipu consulta</strong> y lo
            alineamos con cada registro arqueológico a escalas decimales. Cada hallazgo se enfrenta a dos pruebas contra el azar.
          </p>
          <div className="rise rise-3 mt-8 flex flex-wrap gap-3">
            <Link href="/ranking" className="btn btn-primary">Ver los cinco candidatos <ArrowRight size={16} /></Link>
            <Link href="/laboratorio" className="btn"><FlaskConical size={16} /> Probar el motor</Link>
          </div>
        </div>
        <div className="panel weave rise rise-2 overflow-hidden p-5">
          <div className="mb-2 flex items-center justify-between text-xs text-muted">
            <span>Modelo canónico de Huánuco · 23 colgantes · 3 bloques</span>
            <Link href="/modelo" className="text-ocre hover:underline">explorar →</Link>
          </div>
          <HeroQuipu cords={m.cords} />
        </div>
      </section>

      {/* NÚMEROS */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="panel p-5 rise">
          <div className="text-xs uppercase tracking-wider text-muted">Registros evaluados</div>
          <div className="display mt-2 text-4xl font-semibold"><CountUp to={STATS.evaluated} /></div>
          <div className="mt-1 text-xs text-faint">de {STATS.records} fichas del corpus Medium con ≥ 4 colgantes</div>
        </div>
        <div className="panel p-5 rise rise-1">
          <div className="text-xs uppercase tracking-wider text-muted">p N1 ≤ 0.01</div>
          <div className="display mt-2 text-4xl font-semibold" style={{ color: "var(--ocre)" }}><CountUp to={STATS.pn1} /></div>
          <div className="mt-1 text-xs text-faint">≈ {STATS.expected} esperados por azar: hay señal en el corpus</div>
        </div>
        <div className="panel p-5 rise rise-2">
          <div className="text-xs uppercase tracking-wider text-muted">Sobreviven a BH en N1</div>
          <div className="display mt-2 text-4xl font-semibold" style={{ color: "var(--indigo)" }}><CountUp to={STATS.q1} /></div>
          <div className="mt-1 text-xs text-faint">…y los {STATS.q1} fallan N2: registro decimal genérico, no Huánuco</div>
        </div>
        <div className="panel p-5 rise rise-3">
          <div className="text-xs uppercase tracking-wider text-muted">Pasan N1 y N2</div>
          <div className="display mt-2 text-4xl font-semibold" style={{ color: "var(--jade)" }}><CountUp to={STATS.both} /></div>
          <div className="mt-1 text-xs text-faint">a nivel nominal: el top 5 que proponemos al arqueólogo</div>
        </div>
      </section>

      {/* TOP 5 */}
      <section>
        <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
          <div>
            <div className="kicker">Respuesta al nivel 2</div>
            <h2 className="display mt-2 text-3xl font-semibold">Cinco quipus que reproducen el orden de Huánuco</h2>
          </div>
          <Link href="/ranking" className="btn">Ranking completo <ArrowRight size={16} /></Link>
        </div>
        <div className="grid gap-4 md:grid-cols-5">
          {TOP5.map((r, i) => (
            <Link key={r.key} href={`/ficha?key=${encodeURIComponent(r.key)}`} className={`panel group block p-5 transition hover:-translate-y-1 rise rise-${Math.min(4, i)}`}>
              <div className="flex items-center justify-between">
                <span className="display text-3xl font-semibold" style={{ color: "var(--ocre)" }}>{i + 1}</span>
                <span className="chip mono">{r.scale_label?.split(" ")[0]}</span>
              </div>
              <div className="mono mt-3 text-sm">{r.key}</div>
              <div className="text-lg font-semibold">{r.alias?.split(";").pop()}</div>
              <div className="text-sm text-muted">{r.provenance ?? "—"}</div>
              <div className="mt-4 grid grid-cols-2 gap-2 text-xs">
                <div><div className="text-faint">p N1</div><div className="mono">{r.p?.toFixed(4)}</div></div>
                <div><div className="text-faint">p N2</div><div className="mono">{r.p_decoy?.toFixed(4)}</div></div>
                <div><div className="text-faint">exactas</div><div className="mono">{r.exact}</div></div>
                <div><div className="text-faint">pares</div><div className="mono">{r.pairs}</div></div>
              </div>
              <div className="mt-4 text-xs text-ocre opacity-0 transition group-hover:opacity-100">abrir ficha cuerda por cuerda →</div>
            </Link>
          ))}
        </div>
        <p className="mt-4 text-sm text-faint">
          Nivel de evidencia de los cinco: {TIER_LABEL[3]}. Ninguno sobrevive a la corrección de Benjamini-Hochberg con ambos nulos a la vez:
          los presentamos como <strong className="text-muted">candidatos priorizados</strong>, no como identificaciones.
        </p>
      </section>

      {/* CÓMO */}
      <section className="grid gap-4 md:grid-cols-3">
        {[
          { icon: ScanSearch, t: "1 · Alinear", d: "Smith-Waterman local entre los 23 colgantes del modelo y cada ficha, a escala 1:1, 1/10, 1/100 y ×10. Puntúa valores, pares iguales, continuidad de color y límites de grupo. Un vacío nunca cuenta como cero." },
          { icon: ShieldCheck, t: "2 · Dos nulos", d: "N1 baraja los valores del propio quipu (¿su orden es casual?). N2 baraja las rachas del modelo (¿encaja el orden de Huánuco mejor que otros órdenes?). Un hallazgo serio pasa ambos." },
          { icon: FlaskConical, t: "3 · Verificar", d: "Controles positivos sintéticos (detecta Huánuco a 1/10 con 40 % de ruido), calibración del nulo (5,0 % de falsos positivos a α = 0,05) y sensibilidad del top 5 a los pesos (Jaccard = 1)." },
        ].map(({ icon: Icon, t, d }) => (
          <div key={t} className="panel p-6">
            <Icon size={22} style={{ color: "var(--cochinilla)" }} />
            <h3 className="display mt-3 text-xl font-semibold">{t}</h3>
            <p className="mt-2 text-sm text-muted">{d}</p>
          </div>
        ))}
      </section>

      <section className="panel weave flex flex-wrap items-center justify-between gap-4 p-6">
        <div>
          <div className="kicker">Reproducible</div>
          <p className="mt-1 max-w-2xl text-sm text-muted">
            Esta web ejecuta el mismo motor Python del repositorio (<span className="mono">huaranga.motor</span>) sobre el corpus Medium
            de Open Quipu, verificado con SHA-256 <span className="mono">{META.db_sha256.slice(0, 12)}…</span>. Resultados base: {META.refine.toLocaleString("es-PE")} permutaciones,
            semilla {META.seed}.
          </p>
        </div>
        <Link href="/corpus" className="btn">¿Cómo usamos la base de datos? <ArrowRight size={16} /></Link>
      </section>
    </div>
  );
}
