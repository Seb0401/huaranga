"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { BookOpen, Code2, Database, FlaskConical, Home, ListOrdered, Moon, ScanSearch, ShieldCheck, SlidersHorizontal, Sun } from "lucide-react";
import { REPO } from "@/lib/data";

const NAV = [
  { href: "/", label: "Inicio", icon: Home },
  { href: "/modelo", label: "Modelo", icon: BookOpen },
  { href: "/ranking", label: "Ranking", icon: ListOrdered },
  { href: "/ficha", label: "Ficha", icon: ScanSearch },
  { href: "/pesos", label: "Pesos", icon: SlidersHorizontal },
  { href: "/laboratorio", label: "Laboratorio", icon: FlaskConical },
  { href: "/validacion", label: "Validación", icon: ShieldCheck },
  { href: "/corpus", label: "Uso del corpus", icon: Database },
];

function BrandMark() {
  const cols = ["var(--crema)", "var(--cochinilla)", "var(--ocre)", "var(--indigo)", "var(--crema)"];
  return (
    <svg viewBox="0 0 34 30" width={30} height={26} aria-hidden>
      <path d="M2 5 Q17 9 32 5" stroke="var(--lana)" strokeWidth={3} fill="none" strokeLinecap="round" />
      {cols.map((c, i) => (
        <g key={i}>
          <line x1={5 + i * 6} y1={7} x2={5 + i * 6} y2={22 + (i % 2) * 5} stroke={c} strokeWidth={2.6} strokeLinecap="round" />
          <circle cx={5 + i * 6} cy={14 + (i % 3) * 2} r={1.8} fill="var(--bg)" />
        </g>
      ))}
    </svg>
  );
}

export function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  useEffect(() => {
    try {
      const t = localStorage.getItem("huaranga-theme");
      if (t === "light" || t === "dark") setTheme(t);
    } catch {}
  }, []);
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem("huaranga-theme", theme); } catch {}
  }, [theme]);

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-30 border-b border-line backdrop-blur-xl" style={{ background: "color-mix(in oklab, var(--bg) 78%, transparent)" }}>
        <div className="mx-auto flex max-w-7xl items-center gap-4 px-4 py-3">
          <Link href="/" className="flex items-center gap-2.5">
            <BrandMark />
            <span className="display text-xl font-semibold tracking-tight">Huaranga</span>
          </Link>
          <nav className="ml-2 hidden flex-1 items-center gap-1 lg:flex" aria-label="Secciones">
            {NAV.map(({ href, label, icon: Icon }) => {
              const on = href === "/" ? path === "/" : path.startsWith(href);
              return (
                <Link key={href} href={href}
                  className="flex items-center gap-1.5 rounded-full px-3 py-1.5 text-sm transition"
                  style={{ background: on ? "color-mix(in oklab, var(--cochinilla) 16%, transparent)" : undefined, color: on ? "var(--fg)" : "var(--muted)" }}>
                  <Icon size={15} /> {label}
                </Link>
              );
            })}
          </nav>
          <div className="ml-auto flex items-center gap-2">
            <a href={REPO} target="_blank" rel="noreferrer" className="btn !px-3 !py-2" aria-label="Repositorio en GitHub"><Code2 size={16} /></a>
            <button className="btn !px-3 !py-2" onClick={() => setTheme(theme === "dark" ? "light" : "dark")} aria-label="Cambiar tema">
              {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
            </button>
          </div>
        </div>
        <nav className="flex gap-1 overflow-x-auto px-3 pb-2 lg:hidden" aria-label="Secciones (móvil)">
          {NAV.map(({ href, label, icon: Icon }) => {
            const on = href === "/" ? path === "/" : path.startsWith(href);
            return (
              <Link key={href} href={href} className="flex shrink-0 items-center gap-1.5 rounded-full px-3 py-1.5 text-xs"
                style={{ background: on ? "color-mix(in oklab, var(--cochinilla) 18%, transparent)" : "var(--tint)", color: on ? "var(--fg)" : "var(--muted)" }}>
                <Icon size={13} /> {label}
              </Link>
            );
          })}
        </nav>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-8 sm:py-10">{children}</main>
      <footer className="border-t border-line">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-6 text-xs text-faint">
          <span>Huaranga · <strong className="text-muted">Equipo Void</strong>: Sebastián Raúl Barreda Bejarano, Esteban Daniel Villagarcia Campos, Fernando Alejandro Lizarraga Barrios · Hackatón Global del Quipu 2026 · código MIT</span>
          <span>Corpus: Open Quipu (edición Medium), descargado de su fuente pública y verificado por SHA-256. Modelo etnohistórico: A. Rojas.</span>
        </div>
      </footer>
    </div>
  );
}
