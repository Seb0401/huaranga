"""Pipeline completo: alinear el modelo con cada registro, modelo nulo, ranking y top 5.

Uso:
    python -m huaranga.motor.run --db data/quipus.sqlite --perms 199 --refine 999
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .align import Alignment, Weights, align, record_seq
from .load import Record, ensure_db, find_db, load_records
from .nulls import benjamini_hochberg, decoy_scores, empirical_p, null_scores
from .protocol import Model, get_model
from .sums import find_sum_relations, sum_depth

MIN_PENDANTS = 4
ALPHA = 0.05


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def evaluate(records: list[Record], model: Model, w: Weights, perms: int, refine: int,
             refine_top: int, seed: int, log=print, refine_decoy: int = 2999
             ) -> tuple[pd.DataFrame, dict]:
    rng = np.random.default_rng(seed)
    rows, alns, nulls, decoys = [], {}, {}, {}
    t0 = time.time()
    for k, rec in enumerate(records, 1):
        n = len(rec.pendants)
        base = dict(key=rec.key, quipu_id=rec.quipu_id, kh_id=rec.kh_id, alias=rec.alias,
                    museum=rec.museum, provenance=rec.provenance, n_pendants=n,
                    n_missing=sum(c.value is None for c in rec.pendants),
                    n_cords=len(rec.cords), image_url=rec.image_url)
        rels = find_sum_relations(rec)
        base.update(n_sums=len(rels), sum_depth=sum_depth(rels))
        if n < MIN_PENDANTS:
            rows.append(base | dict(evaluated=False))
            continue
        a = align(model, rec, w)
        cs = record_seq(rec)
        ns = null_scores(model, cs, perms, rng, w)
        ds = decoy_scores(model, cs, perms, rng, w)
        alns[rec.key], nulls[rec.key], decoys[rec.key] = a, ns, ds
        rows.append(base | _aln_row(a, model, ns) | _decoy_row(a, ds) | dict(evaluated=True))
        if k % 50 == 0:
            log(f"  {k}/{len(records)} registros · {time.time() - t0:.0f}s")

    df = pd.DataFrame(rows)
    # Refinar valores p de los mejores candidatos con más permutaciones
    if refine and refine > perms:
        ev0 = df[df.evaluated.fillna(False).astype(bool)]
        cand = ev0.assign(pc=np.maximum(ev0.p, ev0.p_decoy)).sort_values(["pc", "p"]).head(refine_top)
        cand = pd.concat([cand, ev0.sort_values("p").head(refine_top)]).drop_duplicates("key")
        log(f"Refinando {len(cand)} candidatos ({refine} perm. N1, {refine_decoy} señuelos N2)…")
        recs = {r.key: r for r in records}
        for key in cand.key:
            cs = record_seq(recs[key])
            nulls[key] = null_scores(model, cs, refine, rng, w)
            decoys[key] = decoy_scores(model, cs, refine_decoy, rng, w)
            idx = df.index[df.key == key][0]
            new = _aln_row(alns[key], model, nulls[key]) | _decoy_row(alns[key], decoys[key])
            for c, v in new.items():
                df.at[idx, c] = v
    ev = df.evaluated.fillna(False).astype(bool)
    df["p_both"] = np.maximum(df.p, df.p_decoy)  # prueba intersección-unión: rechaza ambos nulos
    for col, src in (("q", "p"), ("q_decoy", "p_decoy"), ("q_both", "p_both")):
        df[col] = np.nan
        df.loc[ev, col] = benjamini_hochberg(df.loc[ev, src].to_numpy())
    df["significant"] = df.q <= ALPHA
    df["tier"] = np.select(
        [df.q_both <= ALPHA,
         (df.q <= ALPHA) & (df.p_decoy <= ALPHA),
         (df.p <= 0.01) & (df.p_decoy <= ALPHA),
         df.q <= ALPHA,
         df.p <= 0.01,
         ev],
        [1, 2, 3, 4, 5, 6], default=7)
    df["evidencia"] = df.tier.map(TIERS)
    df = df.sort_values(["tier", "norm", "p"], ascending=[True, False, True])
    df.insert(0, "rank", range(1, len(df) + 1))
    log(f"Listo en {time.time() - t0:.0f}s · {int(ev.sum())} registros evaluados · "
        f"{int(df.significant.sum())} rechazan N1 (q ≤ {ALPHA}) · "
        f"{int(((df.p <= 0.01) & (df.p_decoy <= ALPHA)).sum())} rechazan N1 y N2 (nominal)")
    return df.reset_index(drop=True), {"alignments": alns, "nulls": nulls, "decoys": decoys}


TIERS = {
    1: "1 · Protocolo específico (corregido)",
    2: "2 · Género decimal (corregido) + orden de Huánuco",
    3: "3 · Orden de Huánuco (nominal)",
    4: "4 · Género decimal (corregido), orden genérico",
    5: "5 · Indicio",
    6: "6 · Sin evidencia",
    7: "— no evaluado",
}


def _decoy_row(a: Alignment, ds: np.ndarray) -> dict:
    return dict(p_decoy=empirical_p(a.score, ds), n_decoys=len(ds))


def _aln_row(a: Alignment, model: Model, ns: np.ndarray) -> dict:
    span = a.corpus_span()
    sd = float(ns.std()) or 1.0
    return dict(
        score=round(a.score, 2), norm=round(a.norm, 4), scale=a.scale,
        scale_label=a.scale_label, exact=a.count("exact"), approx=a.count("approx"),
        mismatch=a.count("mismatch"), missing=a.count("missing"), pairs=a.pairs,
        coverage=round(a.coverage(model), 3), blocks="".join(a.blocks_touched()),
        span_from=(a.matches[0].corpus_order if span else None),
        span_to=(a.matches[-1].corpus_order if span else None),
        p=empirical_p(a.score, ns), z=round((a.score - float(ns.mean())) / sd, 2),
        n_perms=len(ns),
    )


def write_outputs(df: pd.DataFrame, extra: dict, records: list[Record], model: Model,
                  w: Weights, meta: dict, out: Path, top_json: int = 40) -> None:
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "ranking.csv", index=False, encoding="utf-8")
    recs = {r.key: r for r in records}
    detail = {}
    for key in df[df.evaluated.fillna(False).astype(bool)].key.head(top_json):
        a: Alignment = extra["alignments"][key]
        rels = find_sum_relations(recs[key])
        detail[key] = dict(
            matches=[asdict(m) for m in a.matches],
            sums=[r.describe() for r in rels],
            null=np.round(extra["nulls"][key], 2).tolist(),
            decoy=np.round(extra["decoys"][key], 2).tolist(),
        )
    (out / "alignments.json").write_text(json.dumps(detail, ensure_ascii=False), encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "top5.md").write_text(top5_markdown(df, detail, model, meta), encoding="utf-8")


def _s(x) -> str:
    return '—' if x is None or (isinstance(x, float) and np.isnan(x)) else str(x)


def _int(x) -> str:
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else str(int(x))


def top5_markdown(df: pd.DataFrame, detail: dict, model: Model, meta: dict) -> str:
    lines = [
        f"# Top 5 — {model.title}",
        "",
        f"Generado: {meta['generated']} · base `{meta['db']}` (sha256 `{meta['db_sha256'][:12]}…`) · "
        f"{meta['perms']} permutaciones (refinado {meta['refine']}) · semilla {meta['seed']}",
        "",
        "## Dos preguntas distintas, dos modelos nulos",
        "",
        "- **N1 — ¿el orden de los valores del quipu es casual?** Se barajan los valores del propio "
        "registro. Rechazarlo indica un registro estructurado tipo reparto decimal (género amplio).",
        "- **N2 — ¿encaja el orden de Huánuco mejor que otros órdenes?** Se barajan las rachas del "
        "*modelo* (señuelos). Rechazarlo indica afinidad con el protocolo específico, no solo con "
        "cualquier registro estructurado.",
        "",
        "Niveles: " + " · ".join(TIERS[k] for k in range(1, 6)) + ". "
        "Dentro de cada nivel se ordena por puntaje normalizado (1.0 = reproduce el modelo completo).",
        "",
        "| # | Evidencia | Registro | Alias | Procedencia | Escala | Norm. | Exactas | Pares | "
        "p N1 | q N1 | p N2 |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    top = df[df.evaluated.fillna(False).astype(bool)].head(5)
    for _, r in top.iterrows():
        lines.append(
            f"| {r['rank']} | {r.evidencia} | {r.key} | {_s(r.alias)} | {_s(r.provenance)} | "
            f"{r.scale_label} | {r.norm:.3f} | {int(r.exact)} | {int(r.pairs)} | {r.p:.4f} | "
            f"{r.q:.4f} | {r.p_decoy:.4f} |"
        )
    for _, r in top.iterrows():
        d = detail.get(r.key, {})
        lines += ["", f"## {r.key} ({_s(r.alias)})", "",
                  f"- Museo: {_s(r.museum)} · Procedencia: {_s(r.provenance)}",
                  f"- Colgantes: {int(r.n_pendants)} ({int(r.n_missing)} sin dato) · "
                  f"tramo alineado: #{_int(r.span_from)}–#{_int(r.span_to)}",
                  f"- Escala: {r.scale_label} · z = {r.z} frente a N1 · "
                  f"p N1 = {r.p:.4f} ({int(r.n_perms)} perm.) · p N2 = {r.p_decoy:.4f} "
                  f"({int(r.n_decoys)} señuelos)",
                  f"- Relaciones de suma explícitas: {int(r.n_sums)} (profundidad {int(r.sum_depth)})",
                  "", "| Modelo | Valor modelo | Cuerda | Valor | Escalado | Tipo | Par |",
                  "|---|---|---|---|---|---|---|"]
        for m in d.get("matches", []):
            lines.append(
                f"| {m['service']} | {m['model_value']} | #{m['corpus_order']} | "
                f"{'—' if m['corpus_value'] is None else m['corpus_value']} | "
                f"{'—' if m['scaled_value'] is None else round(m['scaled_value'], 1)} | "
                f"{m['kind']} | {'✓' if m['pair'] else ''} |"
            )
        if d.get("sums"):
            lines += ["", "Sumas: " + "; ".join(d["sums"][:6])]
    lines += ["", "## Notas del modelo", ""] + [f"- {n}" for n in model.notes]
    return "\n".join(lines) + "\n"


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Huaranga: buscar el género de Huánuco en el corpus")
    ap.add_argument("--db", default=None, help="ruta a quipus.sqlite (Medium)")
    ap.add_argument("--model", default="huanuco_canonico")
    ap.add_argument("--perms", type=int, default=199)
    ap.add_argument("--refine", type=int, default=9999)
    ap.add_argument("--refine-top", type=int, default=30)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="results/motor")
    args = ap.parse_args(argv)

    db = find_db(args.db) if args.db else ensure_db()
    model = get_model(args.model)
    w = Weights()
    print(f"Cargando {db} …")
    records = load_records(db)
    print(f"{len(records)} registros · modelo {model.name} ({len(model.cords)} cuerdas)")
    df, extra = evaluate(records, model, w, args.perms, args.refine, args.refine_top, args.seed)
    meta = dict(generated=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                db=db.as_posix(), db_sha256=_sha256(db), model=model.name, weights=w.as_dict(),
                perms=args.perms, refine=args.refine, refine_top=args.refine_top, seed=args.seed,
                min_pendants=MIN_PENDANTS, alpha=ALPHA)
    out = Path(args.out) / model.name
    write_outputs(df, extra, records, model, w, meta, out)
    print(f"Resultados en {out}/")
    cols = ["rank", "tier", "key", "alias", "provenance", "scale_label", "norm", "exact", "pairs",
            "p", "q", "p_decoy"]
    print(df[cols].head(10).to_string(index=False))


if __name__ == "__main__":
    main()
