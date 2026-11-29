import Link from "next/link";
import { Activity, ArrowRight, Binary, Fingerprint, FlaskConical, Layers, MapPin, Scale, ScanSearch, ShieldCheck, Sparkles, Target } from "lucide-react";
import models from "@/lib/models.json";
import telar from "@/lib/telar.json";
import { STATS, TOP5, META, EVALUATED } from "@/lib/data";
import { HeroQuipu } from "@/components/hero-quipu";
import { CountUp } from "@/components/ui";
import { BarList, Donut, PMeter, TelarLegend } from "@/components/charts";
import { TelarLink } from "@/components/telar-link";

const MODEL = (models as Record<string, { cords: { value: number; color: string; block: string; service: string; category: string }[] }>).huanuco_canonico;

function countBy<T>(arr: T[], f: (x: T) => string | null | undefined) {
  const m = new Map<string, number>();
  arr.forEach((x) => { const k = f(x); if (k) m.set(k, (m.get(k) ?? 0) + 1); });
  return [...m.entries()].sort((a, b) => b[1] - a[1]);
}

export default function Home() {
  const signal = EVALUATED.filter((r) => r.p !== null && r.p <= 0.05);
  const tiers = [
    { label: "N1 y N2 (orden de Huánuco)", value: EVALUATED.filter((r) => r.tier <= 3).length, color: "var(--ch-exact)" },
    { label: "Solo N1 (decimal genérico)", value: EVALUATED.filter((r) => r.tier === 4).length, color: "var(--ch-indigo)" },
    { label: "Indicio (p N1 ≤ 0,05)", value: EVALUATED.filter((r) => r.tier === 5 && r.p !== null && r.p <= 0.05).length, color: "var(--ch-approx)" },
  ];
  const scales = countBy(signal, (r) => r.scale_label).map(([label, value]) => ({ label, value }));
  const provs = countBy(signal, (r) => r.provenance?.split(",")[0]).slice(0, 6).map(([label, value]) => ({ label, value, icon: <MapPin size={12} className="text-faint" /> }));

  const kpis = [
    { label: "Registros evaluados", value: STATS.evaluated, hint: `de ${STATS.records} fichas del corpus Medium`, tone: "var(--fg)", icon: <Layers size={16} /> },
    { label: "p N1 ≤ 0,01", value: STATS.pn1, hint: `≈ ${STATS.expected} esperados por azar · ×${(STATS.pn1 / STATS.expected).toFixed(1)}`, tone: "var(--ch-approx)", icon: <Activity size={16} /> },
    { label: "Sobreviven a BH en N1", value: STATS.q1, hint: `y los ${STATS.q1} fallan N2: decimal genérico`, tone: "var(--ch-indigo)", icon: <Binary size={16} /> },
    { label: "Pasan N1 y N2", value: STATS.both, hint: "nominal · top 5 propuesto", tone: "var(--ch-exact)", icon: <Target size={16} /> },
  ];

  return (
    <div className="space-y-14">
      {/* HERO */}
      <section className="grid items-center gap-8 lg:grid-cols-[1fr_1.1fr]">
        <div>
          <div className="kicker rise flex items-center gap-2"><Sparkles size={14} /> Equipo Void · Hackatón Global del Quipu 2026 · Pregunta principal: nivel 2 · secundarias: 1 y 3</div>
          <h1 className="display rise rise-1 mt-4 text-4xl font-semibold leading-[1.05] sm:text-[3.4rem]">
            ¿Qué quipus del corpus <span style={{ background: "linear-gradient(90deg,var(--cochinilla),var(--ocre))", WebkitBackgroundClip: "text", color: "transparent" }}>registran como Huánuco</span>?
          </h1>
          <p className="rise rise-2 mt-5 max-w-xl text-lg text-muted">
            Usamos el reparto de 4 huarangas de la visita de 1549 como <strong className="text-fg">quipu consulta</strong>, lo alineamos con cada
            registro arqueológico a escalas decimales y enfrentamos cada hallazgo a dos pruebas contra el azar.
          </p>
          <div className="rise rise-3 mt-7 flex flex-wrap gap-3">
            <Link href="/ficha" className="btn btn-primary"><ScanSearch size={16} /> Abrir el candidato n.º 1</Link>
            <Link href="/laboratorio" className="btn"><FlaskConical size={16} /> Poner a prueba el motor</Link>
          </div>
          <div className="rise rise-4 mt-7 flex flex-wrap gap-2 text-xs">
            {[["600", "quipus QU"], ["52.706", "cuerdas"], ["4", "escalas decimales"], [META.refine.toLocaleString("es-PE"), "permutaciones"]].map(([n, l]) => (
              <span key={l} className="chip !py-1"><span className="mono text-ocre">{n}</span> {l}</span>
            ))}
          </div>
        </div>
        <div className="panel weave rise rise-2 overflow-hidden p-5">
          <div className="mb-2 flex items-center justify-between text-xs text-muted">
            <span className="flex items-center gap-1.5"><Fingerprint size={14} className="text-ocre" /> Modelo canónico de Huánuco · 23 colgantes · 3 bloques</span>
            <Link href="/modelo" className="text-ocre hover:underline">explorar →</Link>
          </div>
          <HeroQuipu cords={MODEL.cords} />
        </div>
      </section>

      <div className="stepped rounded" />

      {/* KPIs */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {kpis.map((k, i) => (
          <div key={k.label} className={`panel glow-card p-5 rise rise-${i}`} style={{ ["--tone" as string]: k.tone }}>
            <div className="flex items-start justify-between">
              <div className="text-[11px] uppercase tracking-wider text-muted">{k.label}</div>
              <span className="icon-badge">{k.icon}</span>
            </div>
            <div className="display mt-1 text-5xl font-semibold" style={{ color: k.tone }}><CountUp to={k.value} /></div>
            <div className="mt-1 text-xs text-faint">{k.hint}</div>
          </div>
        ))}
      </section>

      {/* DASHBOARD */}
      <section className="grid gap-4 lg:grid-cols-3">
        <div className="panel p-5">
          <div className="mb-4 flex items-center gap-2 text-sm font-semibold"><ShieldCheck size={16} className="text-ocre" /> Qué prueba superan los registros con señal</div>
          <Donut data={tiers} sub="con p N1 ≤ 0,05" />
          <p className="mt-3 text-xs text-faint">Los otros {EVALUATED.filter((r) => r.p === null || r.p > 0.05).length} registros evaluados no muestran señal (p N1 &gt; 0,05).</p>
        </div>
        <div className="panel p-5">
          <div className="mb-1 flex items-center gap-2 text-sm font-semibold"><Scale size={16} className="text-ocre" /> Escala a la que encaja el reparto</div>
          <p className="mb-4 text-xs text-faint">{signal.length} registros con p N1 ≤ 0,05</p>
          <BarList data={scales} color="var(--ch-approx)" />
        </div>
        <div className="panel p-5">
          <div className="mb-1 flex items-center gap-2 text-sm font-semibold"><MapPin size={16} className="text-ocre" /> Procedencia de los registros con señal</div>
          <p className="mb-4 text-xs text-faint">Las seis procedencias más frecuentes</p>
          <BarList data={provs} color="var(--ch-indigo)" />
        </div>
      </section>

      {/* TELAR */}
      <section className="panel p-6">
        <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
          <div>
            <div className="kicker flex items-center gap-2"><Sparkles size={14} /> Telar de evidencia</div>
            <h2 className="display mt-1 text-2xl font-semibold">Cada fila es un quipu; cada columna, una cuerda de Huánuco</h2>
            <p className="mt-1 max-w-3xl text-sm text-muted">Los doce primeros del ranking tejidos contra el modelo. Un bloque verde continuo es un tramo copiado del reparto. Haz clic en una fila para abrir su ficha.</p>
          </div>
          <TelarLegend />
        </div>
        <TelarLink rows={telar} model={MODEL.cords} highlight={TOP5.map((r) => r.key)} />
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
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {TOP5.map((r, i) => (
            <Link key={r.key} href={`/ficha?key=${encodeURIComponent(r.key)}`}
              className={`panel glow-card group block p-5 transition hover:-translate-y-1 rise rise-${Math.min(4, i)}`}
              style={{ ["--tone" as string]: i === 0 ? "var(--cochinilla)" : "var(--ocre)" }}>
              <div className="flex items-center justify-between">
                <span className="display text-4xl font-semibold" style={{ color: i === 0 ? "var(--cochinilla)" : "var(--ocre)" }}>{i + 1}</span>
                <span className="chip mono">{r.scale_label?.split(" ")[0]}</span>
              </div>
              <div className="mt-2 text-lg font-semibold">{r.alias?.split(";").pop()}</div>
              <div className="mono text-xs text-faint">{r.key}</div>
              <div className="mt-1 flex items-center gap-1 text-sm text-muted"><MapPin size={12} /> {r.provenance ?? "—"}</div>
              <div className="mt-4 space-y-2.5">
                <PMeter label="p N1 · valores barajados" p={r.p} alpha={0.01} />
                <PMeter label="p N2 · modelos señuelo" p={r.p_decoy} alpha={0.05} />
              </div>
              <div className="mt-4 grid grid-cols-3 gap-2 text-center text-xs">
                <div className="panel-flat py-2"><div className="mono text-base text-fg">{r.norm.toFixed(2)}</div><div className="text-faint">puntaje</div></div>
                <div className="panel-flat py-2"><div className="mono text-base text-fg">{r.exact}</div><div className="text-faint">exactas</div></div>
                <div className="panel-flat py-2"><div className="mono text-base text-fg">{r.pairs}</div><div className="text-faint">pares</div></div>
              </div>
              <div className="mt-3 text-xs text-ocre opacity-60 transition group-hover:opacity-100">ver hilo por hilo →</div>
            </Link>
          ))}
        </div>
        <p className="mt-4 text-sm text-faint">
          Ninguno sobrevive a la corrección de Benjamini-Hochberg con ambos nulos a la vez: son <strong className="text-muted">candidatos priorizados para revisión arqueológica</strong>, no identificaciones.
        </p>
      </section>

      {/* CÓMO */}
      <section>
        <div className="kicker mb-3">Cómo funciona</div>
        <div className="grid gap-4 md:grid-cols-3">
          {[
            { icon: ScanSearch, tone: "var(--ch-indigo)", t: "Alinear", d: "Smith-Waterman local entre los 23 colgantes del modelo y cada ficha, a escala 1:1, 1/10, 1/100 y ×10. Puntúa valores, pares iguales, relación de color y límites de grupo. Un vacío nunca cuenta como cero.", href: "/ficha" },
            { icon: ShieldCheck, tone: "var(--ch-approx)", t: "Dos nulos", d: "N1 baraja los valores del propio quipu (¿su orden es casual?). N2 baraja las rachas del modelo (¿el orden de Huánuco encaja mejor que otros?). Un hallazgo serio pasa ambos.", href: "/validacion" },
            { icon: FlaskConical, tone: "var(--ch-exact)", t: "Verificar", d: "6/6 controles positivos detectados, nulo calibrado (5,0 % de falsos positivos con α = 0,05) y top 5 estable ante 7 variantes de pesos (Jaccard = 1).", href: "/laboratorio" },
          ].map(({ icon: Icon, t, d, tone, href }, i) => (
            <Link key={t} href={href} className="panel glow-card group p-6 transition hover:-translate-y-1" style={{ ["--tone" as string]: tone }}>
              <div className="flex items-center gap-3">
                <span className="icon-badge"><Icon size={18} /></span>
                <span className="mono text-xs text-faint">0{i + 1}</span>
              </div>
              <h3 className="display mt-3 text-xl font-semibold">{t}</h3>
              <p className="mt-2 text-sm text-muted">{d}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="panel weave flex flex-wrap items-center justify-between gap-4 p-6">
        <div className="flex items-start gap-4">
          <span className="icon-badge" style={{ ["--tone" as string]: "var(--ch-exact)" }}><ShieldCheck size={18} /></span>
          <div>
            <div className="kicker">Reproducible y verificable</div>
            <p className="mt-1 max-w-2xl text-sm text-muted">
              Esta web ejecuta el mismo motor Python del repositorio (<span className="mono">huaranga.motor</span>) sobre el corpus Medium de Open Quipu,
              verificado con SHA-256 <span className="mono">{META.db_sha256.slice(0, 12)}…</span>. Resultados base: {META.refine.toLocaleString("es-PE")} permutaciones, semilla {META.seed}.
            </p>
          </div>
        </div>
        <Link href="/corpus" className="btn">¿Cómo usamos la base de datos? <ArrowRight size={16} /></Link>
      </section>
    </div>
  );
}
