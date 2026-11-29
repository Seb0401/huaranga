// Aproximación visual de códigos de color OKR/Ascher (solo para dibujar, como en motor/draw.py).
// El motor compara colores de forma relacional (igual o distinto a la cuerda anterior), no por nombre.
export const OKR_HEX: Record<string, string> = {
  W: "#efe9dc", AB: "#9a6a3a", MB: "#8b4a2b", KB: "#4b2e1a", YB: "#c99a4b", LB: "#c8a06a", NB: "#7a5230",
  HB: "#b07040", DB: "#5a3a20", RB: "#9b3b2b", B: "#3f6fa8", BB: "#26364f", BG: "#2f6b5a", GG: "#7d8a7a",
  G: "#5a9a6a", YG: "#a8a85a", RL: "#b23a3a", R: "#c23a33", BL: "#2a2a2a", KG: "#4a5a4a", LK: "#a08868",
  GR: "#8a8a8a", PK: "#d08a9a", Y: "#d8b84a", RD: "#b83a2a", VB: "#6a4a6a",
};

export function cordColors(code: string | null | undefined): string[] {
  if (!code) return ["#8d8577"];
  const parts = code.replace(/-/g, ":").replace(/\*/g, ":").split(/[:%]/).filter(Boolean);
  const cols = parts.map((p) => OKR_HEX[p] ?? "#a89a88");
  return cols.length ? cols : ["#8d8577"];
}

export const KIND_COLOR: Record<string, string> = {
  exact: "var(--ch-exact)", approx: "var(--ch-approx)", mismatch: "var(--ch-mismatch)", missing: "var(--na)",
};
export const KIND_LABEL: Record<string, string> = {
  exact: "Exacta", approx: "Aproximada", mismatch: "Distinta", missing: "Sin dato",
};
export const BLOCK_COLOR: Record<string, string> = {
  A: "var(--indigo)", B: "var(--ocre)", C: "var(--cochinilla)", D: "var(--jade)",
};
