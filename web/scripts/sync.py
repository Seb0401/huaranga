"""Copia al proyecto web el motor y los resultados ya versionados del repositorio.

    python web/scripts/sync.py

- El motor `src/huaranga/motor` se copia en `web/api/py/huaranga/motor` para que la función
  Python de Vercel lo empaquete (Vercel usa `web/` como raíz). La copia debe ser idéntica:
  `tests/test_web_sync.py` lo comprueba.
- `results/motor/huanuco_canonico/ranking.csv` se convierte en un JSON con columnas de resumen
  (sin valores cuerda por cuerda). Los documentos Markdown se copian en `web/content/`.
- No se copia el corpus: la API lo descarga de github.com/open-quipu/quipus y verifica su SHA-256.
"""

from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web"
MOTOR = ROOT / "src" / "huaranga" / "motor"
DEST = WEB / "api" / "py" / "huaranga" / "motor"
RES = ROOT / "results" / "motor" / "huanuco_canonico"

ENGINE_FILES = ["__init__.py", "align.py", "load.py", "nulls.py", "protocol.py", "sums.py"]
DOCS = {
    "validacion.md": RES / "validacion.md",
    "contraste_n2.md": RES / "contraste_n2.md",
    "top5.md": RES / "top5.md",
    "uso-del-corpus.md": ROOT / "docs" / "motor" / "uso-del-corpus.md",
    "firma.md": ROOT / "docs" / "motor" / "firma.md",
}
COLS = {
    "rank": int, "key": str, "quipu_id": str, "kh_id": str, "alias": str, "museum": str,
    "provenance": str, "n_pendants": int, "n_missing": int, "image_url": str, "n_sums": int,
    "norm": float, "scale_label": str, "exact": int, "approx": int, "pairs": int,
    "coverage": float, "blocks": str, "span_from": int, "span_to": int, "p": float, "z": float,
    "p_decoy": float, "q": float, "q_decoy": float, "evaluated": str, "tier": int, "evidencia": str,
}


def _cast(fn, v: str):
    if v == "":
        return None
    if fn is int:
        return int(float(v))
    if fn is float:
        return round(float(v), 6)
    return v


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    (DEST.parent / "__init__.py").write_text('"""Copia del paquete huaranga para la API web."""\n', encoding="utf-8")
    for f in ENGINE_FILES:
        shutil.copyfile(MOTOR / f, DEST / f)
    rows = []
    with open(RES / "ranking.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            row = {k: _cast(fn, r[k]) for k, fn in COLS.items()}
            row["evaluated"] = r["evaluated"] == "True"
            rows.append(row)
    meta = json.loads((RES / "meta.json").read_text(encoding="utf-8"))
    out = {"meta": meta, "rows": rows}
    (WEB / "lib" / "ranking.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from huaranga.motor.protocol import MODELS

    models = {
        name: {"title": m.title, "source": m.source, "notes": list(m.notes), "total": m.total,
               "block_titles": m.block_titles,
               "cords": [{"service": c.service, "category": c.category, "block": c.block, "value": c.value,
                          "color": c.color, "subsidiaries": [{"service": a, "value": b, "color": d}
                                                             for a, b, d in c.subsidiaries]}
                         for c in m.cords]}
        for name, m in MODELS.items()
    }
    (WEB / "lib" / "models.json").write_text(json.dumps(models, ensure_ascii=False, indent=1), encoding="utf-8")
    # Telar de evidencia: tipo de coincidencia por cuerda del modelo para los 12 primeros registros.
    # Solo guarda la categoría (exacta/aprox./distinta/sin dato), no valores del corpus.
    db = ROOT / "data" / "quipus.sqlite"
    if db.exists():
        from huaranga.motor.align import align
        from huaranga.motor.load import load_records

        recs = {r.key: r for r in load_records(db)}
        model = MODELS["huanuco_canonico"]
        telar = []
        for row in [r for r in rows if r["evaluated"]][:12]:
            a = align(model, recs[row["key"]])
            kinds = [None] * len(model.cords)
            for m in a.matches:
                kinds[m.i] = m.kind
            telar.append({"key": row["key"], "alias": row["alias"], "rank": row["rank"], "tier": row["tier"],
                          "norm": round(a.norm, 4), "scale": a.scale_label, "kinds": kinds,
                          "pairs": [bool(m.pair) for m in sorted(a.matches, key=lambda m: m.i)]})
        (WEB / "lib" / "telar.json").write_text(json.dumps(telar, ensure_ascii=False), encoding="utf-8")
    (WEB / "content").mkdir(exist_ok=True)
    for name, src in DOCS.items():
        shutil.copyfile(src, WEB / "content" / name)
    print(f"motor -> {DEST.relative_to(ROOT)} | {len(rows)} registros -> web/lib/ranking.json")


if __name__ == "__main__":
    main()
