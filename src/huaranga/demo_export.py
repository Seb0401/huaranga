"""Exporta la evidencia derivada de Genome Engine para la demo conjunta."""

import argparse
import csv
from hashlib import file_digest
import json
from pathlib import Path

from .genome.loader import load_cords


SECTIONS = ("E1", "E2", "L1", "L2", "E3", "L3")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def describe_cords(record, detections, total):
    components = [d for d in detections if d["motif"] == "componente de Huánuco"]
    if len(components) != len(SECTIONS):
        raise ValueError(f"{record.quipu_id} requiere seis componentes de Huánuco.")
    sections = {
        item["cord_id"]: section
        for section, group in zip(SECTIONS, components)
        for item in group["cords"]
    }
    positions = {cord.cord_id: i for i, cord in enumerate(record.top_level)}
    first, last = min(positions[key] for key in sections), max(positions[key] for key in sections)
    window = record.top_level[first:last + 1]
    evidence = []
    for i, cord in enumerate(window):
        section = sections.get(cord.cord_id)
        following = window[i + 1] if i + 1 < len(window) else None
        cut = False
        transition = None
        if following:
            cut = bool(cord.group_id and following.group_id and cord.group_id != following.group_id)
            same_scored_group = section in SECTIONS[:4] and section == sections.get(following.cord_id)
            if same_scored_group and cord.color_is_known and following.color_is_known:
                transition = "R" if cord.color_pattern == following.color_pattern else "C"
        evidence.append({
            "position": i + 1,
            "ordinal": cord.recorded_order,
            "id": cord.cord_id,
            "section": section,
            "share": cord.value / total if section else None,
            "transition": transition,
            "cut": cut,
            "children": len(record.children_of(cord.cord_id)),
        })
    return evidence


def describe_candidate(row, records, source):
    qu, index = row["quipu_id"], row["record_index"]
    record = records[(qu, index)]
    details = read_json(source / f"{qu}-{index}.json")
    total = sum(row["components"])
    return {
        "rank": row["rank"],
        "qu": qu,
        "kh": row["kh_ids"][index - 1],
        "score": row["score"],
        "numeric": row["dimensions"]["proporciones"],
        "chromatic": row["dimensions"]["color"],
        "dimensions": row["dimensions"],
        "windows": row["stats"]["windows"],
        "shares": [value / total for value in row["components"]],
        "cords": describe_cords(record, details["detections"], total),
    }


def comparison_data(source, plan, db):
    results = read_json(source / "experimentos.json")
    with db.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    if digest != results["sqlite_sha256"]:
        raise ValueError("El SQLite difiere del que usó Genome Engine.")

    records = load_cords(db)
    candidates = [describe_candidate(row, records, source) for row in results["top"]]
    raw = read_csv(source / "ranking.csv")
    family_leaders = {}
    best_by_qu = {}
    for row in raw:
        family_leaders.setdefault(row["family"], row)
        best_by_qu.setdefault(row["quipu_id"], row)
    family_ranks = {name: i for i, name in enumerate(family_leaders, 1)}
    reduced = [row["quipu_id"] for row in family_leaders.values()]
    if reduced[:6] != [row["qu"] for row in candidates]:
        raise ValueError("El orden de Genome Engine difiere entre su CSV y sus fichas.")

    plan_rows = read_csv(plan / "ranking.csv")
    plan_by_qu = {row["qu"]: row for row in plan_rows}
    plan_coverage = {row["qu"]: row for row in read_csv(plan / "cobertura.csv")}
    shown = [row["qu"] for row in plan_rows[:6]] + [row["qu"] for row in candidates]
    cross = {}
    for qu in dict.fromkeys(shown):
        row = best_by_qu.get(qu)
        genome = None
        if row:
            family = row["family"]
            genome = {
                "rawRank": int(row["puesto_sin_colapsar"]),
                "familyRank": family_ranks[family],
                "representative": family_leaders[family]["quipu_id"],
            }
        coverage = plan_coverage[qu]
        plan_hit = plan_by_qu.get(qu)
        cross[qu] = {
            "plan": {
                "rank": int(plan_hit["puesto"]) if plan_hit else None,
                "ordinals": [int(plan_hit["ordinal_inicio"]), int(plan_hit["ordinal_fin"])] if plan_hit else None,
                "status": coverage["resultado"],
                "maxCords": int(coverage["max_colgantes_en_ficha"]),
                "consecutive": int(coverage["ventanas_consecutivas"]),
            },
            "genome": genome,
        }

    before_families = [
        {"qu": row["quipu_id"], "representative": family_leaders[row["family"]]["quipu_id"]}
        for row in raw[:5]
    ]
    return {
        "candidates": candidates,
        "corpusSha256": digest,
        "weights": results["weights"],
        "eligibleRecords": len(raw),
        "families": len(family_leaders),
        "sharedEligible": len(plan_by_qu.keys() & best_by_qu.keys()),
        "beforeFamilies": before_families,
        "cross": cross,
        "permutations": results["permutations"],
        "significant": sum(float(row["q_by"]) < 0.05 for row in raw),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origen", type=Path, default=Path("results/genome"))
    parser.add_argument("--plan", type=Path, default=Path("results"))
    parser.add_argument("--db", type=Path, default=Path("data/quipus.sqlite"))
    parser.add_argument("--salida", type=Path, default=Path("results/genome-demo-data.js"))
    args = parser.parse_args()
    data = comparison_data(args.origen, args.plan, args.db)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(f"window.genomeDemoData = {payload};\n", encoding="utf-8", newline="\n")
    print(args.salida.resolve())


if __name__ == "__main__":
    main()
