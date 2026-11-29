"use client";

import { useRouter } from "next/navigation";
import { Telar, type TelarRow } from "./charts";

export function TelarLink({ rows, model, highlight }: { rows: TelarRow[]; model: { service: string; block: string; value: number }[]; highlight?: string[] }) {
  const router = useRouter();
  return <Telar rows={rows} model={model} highlight={highlight} onPick={(k) => router.push(`/ficha?key=${encodeURIComponent(k)}`)} />;
}
