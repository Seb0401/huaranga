import ranking from "./ranking.json";

export type RankRow = {
  rank: number; key: string; quipu_id: string; kh_id: string; alias: string | null; museum: string | null;
  provenance: string | null; n_pendants: number; n_missing: number; image_url: string | null; n_sums: number;
  norm: number; scale_label: string | null; exact: number; approx: number; pairs: number; coverage: number;
  blocks: string | null; span_from: number | null; span_to: number | null; p: number | null; z: number | null;
  p_decoy: number | null; q: number | null; q_decoy: number | null; evaluated: boolean; tier: number; evidencia: string;
};

export const META = ranking.meta as {
  generated: string; db_sha256: string; model: string; perms: number; refine: number; seed: number; alpha: number;
  weights: Record<string, number>;
};
export const ROWS = ranking.rows as RankRow[];
export const EVALUATED = ROWS.filter((r) => r.evaluated);
export const TOP5 = EVALUATED.slice(0, 5);

export const STATS = (() => {
  const ev = EVALUATED;
  const pn1 = ev.filter((r) => r.p !== null && r.p <= 0.01).length;
  const q1 = ev.filter((r) => r.q !== null && r.q <= 0.05).length;
  const both = ev.filter((r) => r.p !== null && r.p <= 0.01 && r.p_decoy !== null && r.p_decoy <= 0.05).length;
  return { records: ROWS.length, evaluated: ev.length, pn1, expected: +(0.01 * ev.length).toFixed(1), q1, both };
})();

export const TIER_LABEL: Record<number, string> = {
  1: "Protocolo específico (corregido)",
  2: "Género decimal + orden de Huánuco",
  3: "Orden de Huánuco (nominal)",
  4: "Género decimal, orden genérico",
  5: "Indicio",
  6: "Sin evidencia",
};
export const TIER_COLOR: Record<number, string> = {
  1: "var(--ch-exact)", 2: "var(--ch-exact)", 3: "var(--ch-exact)", 4: "var(--ch-indigo)", 5: "var(--ch-approx)", 6: "var(--muted)",
};

export const REPO = "https://github.com/Seb0401/huaranga";
export const CORPUS = "https://github.com/open-quipu/quipus";
