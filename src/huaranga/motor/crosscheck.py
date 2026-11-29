"""Contraste N1/N2 de candidatos elegidos por otros métodos.

Pregunta: dado un top 5 elegido por OTRO método (Genome, firma del plan…), ¿esos registros
reproducen el orden específico del protocolo de Huánuco (N2) o solo comparten estructura
genérica (N1)? Es un contraste confirmatorio: los candidatos se fijan antes de probar, así
que la corrección BH se hace dentro de cada lista de 5.

Alcance: N2 mide afinidad con el ORDEN del modelo canónico bajo el alineamiento de
huaranga.motor. Un candidato que no pasa N2 puede seguir siendo válido para la pregunta
que su propio método plantea (p. ej. proporciones o aritmética de Inkawasi).

    python -m huaranga.motor.crosscheck
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .align import Weights, align, record_seq
from .load import ensure_db, find_db, get_record, load_records
from .nulls import benjamini_hochberg, decoy_scores, empirical_p, null_scores
from .protocol import get_model

LISTS = {
    "Genome Engine": ["KH0503", "KH0172", "KH0073", "KH0164", "KH0101"],
    "Firma del plan": ["KH0232", "KH0246", "KH0449", "KH0117", "KH0168"],
    "huaranga.motor (N1+N2)": ["KH0384", "KH0154", "KH0469", "KH0466", "KH0519"],
}


def crosscheck(records, model, lists: dict, perms: int, decoys: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for method, khs in lists.items():
        block = []
        for pos, kh in enumerate(khs, 1):
            rec = get_record(records, kh)
            a = align(model, rec, Weights())
            cs = record_seq(rec)
            p1 = empirical_p(a.score, null_scores(model, cs, perms, rng))
            p2 = empirical_p(a.score, decoy_scores(model, cs, decoys, rng))
            block.append(dict(método=method, puesto=pos, registro=rec.key, alias=rec.alias,
                              procedencia=rec.provenance, colgantes=len(rec.pendants),
                              escala=a.scale_label, puntaje=round(a.norm, 3),
                              exactas=a.count("exact"), p_N1=p1, p_N2=p2))
        b = pd.DataFrame(block)
        b["q_N1"] = benjamini_hochberg(b.p_N1.to_numpy())
        b["q_N2"] = benjamini_hochberg(b.p_N2.to_numpy())
        b["veredicto"] = np.select(
            [(b.q_N1 <= 0.05) & (b.q_N2 <= 0.05), b.q_N1 <= 0.05, b.p_N1 <= 0.05],
            ["específico de Huánuco", "estructura decimal genérica", "indicio débil"],
            default="sin señal frente a Huánuco")
        rows.append(b)
    return pd.concat(rows, ignore_index=True)


def to_markdown(df: pd.DataFrame, perms: int, decoys: int, seed: int) -> str:
    out = ["# Contraste N1/N2 de los top 5 de cada método", "",
           f"{perms} permutaciones N1 y {decoys} modelos señuelo N2 por registro · semilla {seed} · "
           "BH dentro de cada lista de 5 (candidatos fijados antes de la prueba).", "",
           "- **N1**: ¿el orden de los valores del quipu es casual? (valores barajados)",
           "- **N2**: ¿el orden *de Huánuco* encaja mejor que otros órdenes del mismo modelo? "
           "(rachas del modelo reordenadas)", "",
           "**Alcance:** N2 mide afinidad con el orden del modelo canónico de 23 cuerdas bajo el "
           "alineamiento de `huaranga.motor`. No refuta lo que cada método prueba por su cuenta "
           "(p. ej. proporciones o la aritmética de Inkawasi en Genome).", ""]
    for method, b in df.groupby("método", sort=False):
        out += [f"## {method}", "",
                "| # | Registro | Alias | Procedencia | Escala | Puntaje | Exactas | p N1 | q N1 | p N2 | q N2 | Veredicto |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in b.iterrows():
            out.append(f"| {r.puesto} | {r.registro} | {r.alias or '—'} | {r.procedencia or '—'} | "
                       f"{r.escala} | {r.puntaje:.3f} | {r.exactas} | {r.p_N1:.4f} | {r.q_N1:.4f} | "
                       f"{r.p_N2:.4f} | {r.q_N2:.4f} | {r.veredicto} |")
        n2 = int((b.p_N2 <= 0.05).sum())
        out += ["", f"Pasan N2 (p ≤ 0.05): **{n2}/5** · tras BH: **{int((b.q_N2 <= 0.05).sum())}/5**.", ""]
        if "motor" in method:
            out += ["⚠️ **No confirmatorio:** esta lista se eligió por su p N1 y p N2 en estos mismos "
                    "datos, así que volver a probarla es circular. La corrección válida para ella es "
                    "sobre los 575 registros, y ahí **ninguno sobrevive a BH con ambos nulos a la vez** "
                    "(ver `top5.md`). Se incluye solo como referencia de escala.", ""]
    return "\n".join(out) + "\n"


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=None)
    ap.add_argument("--perms", type=int, default=9999)
    ap.add_argument("--decoys", type=int, default=4999)
    ap.add_argument("--seed", type=int, default=1549)
    ap.add_argument("--out", default="results/motor/huanuco_canonico")
    args = ap.parse_args(argv)
    records = load_records(find_db(args.db) if args.db else ensure_db())
    df = crosscheck(records, get_model(), LISTS, args.perms, args.decoys, args.seed)
    md = to_markdown(df.fillna({"alias": "", "procedencia": ""}), args.perms, args.decoys, args.seed)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "contraste_n2.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
