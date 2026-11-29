// Cliente de la API del motor (función Python en /api/py/*).

export type Weights = {
  exact: number; approx: number; pair: number; color: number; boundary: number; tol: number; skip: number;
};
export const DEFAULT_WEIGHTS: Weights = { exact: 3, approx: 1, pair: 2, color: 0.5, boundary: 1, tol: 0.25, skip: 2 };

export type Match = {
  i: number; j: number; service: string; category: string; block: string; model_value: number;
  corpus_order: number | null; corpus_value: number | null; scaled_value: number | null;
  corpus_color: string | null; kind: "exact" | "approx" | "mismatch" | "missing"; pair: boolean;
};
export type Pendant = {
  j: number; order: number | null; value: number | null; status: string; color: string | null;
  group: number | null; children: number;
};
export type AlignResult = {
  key: string; alias: string | null; museum: string | null; provenance: string | null; image_url: string | null;
  n_pendants: number; score: number; self_score: number; norm: number; scale: number; scale_label: string;
  exact: number; approx: number; mismatch: number; missing: number; pairs: number; coverage: number;
  blocks: string[]; matches: Match[]; window: [number, number]; pendants: Pendant[];
  sums?: { count: number; depth: number; examples: string[] };
};
export type NullsResult = {
  observed: number; self_score: number; perms: number; seed: number; n1: number[]; n2: number[]; p_n1: number; p_n2: number;
};
export type CustomResult = AlignResult & NullsResult;
export type RerankRow = {
  kinds: (string | null)[]; key: string; alias: string | null; provenance: string | null; tier: number; evidencia: string; base_rank: number;
  base_norm: number; norm: number; scale_label: string; exact: number; pairs: number; p: number; p_decoy: number | null;
};
export type RerankResult = { candidates: RerankRow[]; top5: string[]; base_top5: string[]; jaccard: number };
export type ModelCord = {
  service: string; category: string; block: string; value: number; color: string;
  subsidiaries: { service: string; value: number; color: string }[];
};
export type ModelInfo = {
  title: string; source: string; notes: string[]; total: number; block_titles: Record<string, string>; cords: ModelCord[];
};

async function call<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(`/api/py/${path}`, {
    method: body === undefined ? "GET" : "POST",
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!res.ok) {
    let detail = `${res.status}`;
    try { const j = await res.json(); detail = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail); } catch {}
    throw new Error(`El motor respondió con error: ${detail}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => call<{ ok: boolean; records: number; sha256: string; verified: boolean; python: string; source: string }>("health"),
  models: () => call<Record<string, ModelInfo>>("models"),
  align: (key: string, model: string, weights: Weights) => call<AlignResult>("align", { key, model, weights }),
  nulls: (key: string, model: string, weights: Weights, perms: number, seed: number) =>
    call<NullsResult>("nulls", { key, model, weights, perms, seed }),
  rerank: (model: string, weights: Weights, p_max: number) => call<RerankResult>("rerank", { model, weights, p_max }),
  custom: (cords: { value: number | null; color: string | null; group: number | null }[], model: string, weights: Weights, perms: number, seed: number) =>
    call<CustomResult>("custom", { cords, model, weights, perms, seed }),
};
