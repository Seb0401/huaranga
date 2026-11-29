"""Validación: ¿el detector encuentra lo que debe y no inventa lo que no hay?

1. Controles positivos: versiones sintéticas del modelo (1:1, 1/10, con ruido, con datos
   faltantes, incrustada en un quipu real largo) -> deben salir con p bajo y arriba del ranking.
2. Control negativo / calibración: registros reales con valores barajados -> la tasa de
   p ≤ 0.05 debe rondar 5 % (si no, el modelo nulo está mal calibrado).
3. Sensibilidad: variar cada peso y medir la estabilidad del top 5 (Jaccard).

Requiere haber corrido `python -m huaranga.motor.run` antes (usa results/<modelo>/ranking.csv).
"""

from __future__ import annotations

import argparse
import copy
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from .align import Weights, align, record_seq
from .load import Record, find_db, load_records
from .nulls import decoy_scores, empirical_p, null_scores, permute_values
from .protocol import Model, get_model


def embed(host: Record, syn: Record, at: float = 0.5) -> Record:
    """Inserta los colgantes de `syn` en medio de los colgantes de `host`."""
    pend = [copy.copy(c) for c in host.pendants]
    k = int(len(pend) * at)
    gmax = max((c.group_id or 0 for c in pend), default=0)
    ins = []
    for c in syn.pendants:
        c2 = copy.copy(c)
        c2.group_id = (c.group_id or 0) + gmax + 1000
        ins.append(c2)
    seq = pend[:k] + ins + pend[k:]
    for i, c in enumerate(seq, 1):
        c.order = i
        c.parent_id = None
    return Record(host.quipu_id, host.record_index, f"{host.kh_id}+SYN", "incrustado", None, None,
                  None, seq, synthetic=True)


def positive_controls(model: Model, records: list[Record], rng, perms: int) -> list[dict]:
    host = max(records, key=lambda r: len(r.pendants) if len(r.pendants) < 400 else 0)
    cases = [
        ("1:1 limpio", model.to_record(1, rng=rng)),
        ("1/10 limpio (pachaca)", model.to_record(10, rng=rng)),
        ("1/10 + 20 % ruido", model.to_record(10, rng=rng, noise=0.2)),
        ("1/10 + 20 % ruido + 15 % sin dato", model.to_record(10, rng=rng, noise=0.2, missing=0.15)),
        ("1/10 + 40 % ruido + 20 % sin dato", model.to_record(10, rng=rng, noise=0.4, missing=0.2)),
        (f"1/10 + 20 % ruido incrustado en {host.key} ({len(host.pendants)} cuerdas)",
         embed(host, model.to_record(10, rng=rng, noise=0.2))),
    ]
    out = []
    for name, rec in cases:
        a = align(model, rec)
        cs = record_seq(rec)
        out.append(dict(control=name, norm=round(a.norm, 3), escala=a.scale_label,
                        exactas=a.count("exact"),
                        p_N1=empirical_p(a.score, null_scores(model, cs, perms, rng)),
                        p_N2=empirical_p(a.score, decoy_scores(model, cs, perms, rng))))
    return out


def calibration(model: Model, records: list[Record], rng, n: int, perms: int) -> dict:
    """Registros reales con valores barajados: deberían dar p ~ Uniforme(0,1)."""
    pool = [r for r in records if 8 <= len(r.pendants) <= 300]
    pick = rng.choice(len(pool), size=min(n, len(pool)), replace=False)
    ps, pd_ = [], []
    for i in pick:
        rec = pool[i]
        cs = record_seq(rec)
        cs.values = permute_values(cs.values, 1, rng)[0]
        shuffled = copy.deepcopy(rec)
        for c, v in zip(shuffled.pendants, cs.values):
            c.value = None if np.isnan(v) else int(v)
        a = align(model, shuffled)
        ps.append(empirical_p(a.score, null_scores(model, cs, perms, rng)))
        pd_.append(empirical_p(a.score, decoy_scores(model, cs, perms, rng)))
    ps, pd_ = np.array(ps), np.array(pd_)
    return dict(n=len(ps), tasa_p05=float((ps <= 0.05).mean()), tasa_p01=float((ps <= 0.01).mean()),
                p_mediana=float(np.median(ps)), tasa_p05_N2=float((pd_ <= 0.05).mean()))


def decoy_on_real(model: Model, records: list[Record], rng, ranking: pd.DataFrame, perms: int) -> dict:
    """N2 sobre registros reales SIN señal (p N1 > 0.5): su p N2 debería ser ~uniforme."""
    ev = ranking[ranking.evaluated.astype(bool) & (ranking.p > 0.5)]
    keys = ev.sample(min(40, len(ev)), random_state=1).key
    recs = {r.key: r for r in records}
    ps = np.array([empirical_p(align(model, recs[k]).score,
                               decoy_scores(model, record_seq(recs[k]), perms, rng)) for k in keys])
    return dict(n=len(ps), tasa_p05=float((ps <= 0.05).mean()), p_mediana=float(np.median(ps)))


WEIGHT_VARIANTS = {
    "sin pares": dict(pair=0.0, pair_miss=0.0),
    "sin color": dict(color=0.0),
    "sin límites de grupo": dict(boundary=0.0, boundary_miss=0.0),
    "tolerancia 10 %": dict(tol=0.10),
    "tolerancia 40 %": dict(tol=0.40),
    "exacta ×2/3": dict(exact=2.0),
    "saltos más caros": dict(skip=3.0),
}


def sensitivity(model: Model, records: list[Record], ranking: pd.DataFrame) -> list[dict]:
    """Con el conjunto de candidatos (p N1 ≤ 0.01) fijo, re-ordenar con pesos alterados."""
    cand = ranking[ranking.p <= 0.01]
    base_top = list(ranking[ranking.evaluated.astype(bool)].key.head(5))
    recs = {r.key: r for r in records}
    out = []
    for name, ch in WEIGHT_VARIANTS.items():
        w = replace(Weights(), **ch)
        norms = {k: align(model, recs[k], w).norm for k in cand.key}
        # mantener los niveles de evidencia y reordenar dentro de cada nivel
        tiers = dict(zip(cand.key, cand.tier))
        top = sorted(norms, key=lambda k: (tiers[k], -norms[k]))[:5]
        j = len(set(top) & set(base_top)) / len(set(top) | set(base_top))
        out.append(dict(variante=name, jaccard_top5=round(j, 2), top5=", ".join(top)))
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=None)
    ap.add_argument("--model", default="huanuco_canonico")
    ap.add_argument("--perms", type=int, default=999)
    ap.add_argument("--calib", type=int, default=60)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default="results/motor")
    args = ap.parse_args(argv)

    rng = np.random.default_rng(args.seed)
    model = get_model(args.model)
    records = load_records(find_db(args.db))
    out = Path(args.out) / model.name
    ranking = pd.read_csv(out / "ranking.csv")

    print("Controles positivos…")
    pos = pd.DataFrame(positive_controls(model, records, rng, args.perms))
    ev = ranking[ranking.evaluated.astype(bool)]
    pos["supera_al_mejor_real"] = pos.norm > ev.norm.max()
    print(pos.to_string(index=False))
    print("Calibración (control negativo)…")
    cal = calibration(model, records, rng, args.calib, 199)
    print(cal)
    print("N2 sobre registros reales sin señal…")
    dor = decoy_on_real(model, records, rng, ranking, 499)
    print(dor)
    print("Sensibilidad…")
    sens = pd.DataFrame(sensitivity(model, records, ranking))
    print(sens.to_string(index=False))

    md = [f"# Validación — {model.title}", "",
          "## 1. Controles positivos", "",
          "Versiones sintéticas del modelo. Deben detectarse (p bajo) y superar al mejor registro real.", "",
          pos.to_markdown(index=False), "",
          "## 2. Control negativo (calibración del modelo nulo)", "",
          f"{cal['n']} registros reales con valores barajados. Si el nulo está bien calibrado, "
          f"≈5 % deben dar p ≤ 0.05.", "",
          f"- N1 — tasa p ≤ 0.05: **{cal['tasa_p05']:.1%}** · p ≤ 0.01: {cal['tasa_p01']:.1%} · "
          f"mediana p: {cal['p_mediana']:.2f}",
          f"- N2 — tasa p ≤ 0.05: **{cal['tasa_p05_N2']:.1%}**", "",
          f"N2 sobre {dor['n']} registros reales sin señal (p N1 > 0.5): tasa p ≤ 0.05 = "
          f"**{dor['tasa_p05']:.1%}**, mediana p = {dor['p_mediana']:.2f}.", "",
          "## 3. Sensibilidad del top 5 a los pesos", "",
          "Conjunto de candidatos fijo (p N1 ≤ 0.01); se reordena con cada variante. "
          "Jaccard = 1 significa el mismo top 5.", "",
          sens.to_markdown(index=False), ""]
    (out / "validacion.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Escrito {out / 'validacion.md'}")


if __name__ == "__main__":
    main()
