"""API del motor Huaranga (función Python en Vercel).

Todas las rutas /api/py/* llegan aquí (rewrite en web/vercel.json).
Local: `npm run dev:py` (uvicorn en :8000; Next reenvía /api/py/* en desarrollo).

No redistribuimos el corpus: en el primer arranque la función descarga la edición Medium
desde github.com/open-quipu/quipus, comprueba su SHA-256 contra el de los resultados
publicados y la carga en memoria. Las respuestas devuelven solo el tramo alineado de un
registro a la vez (lo mismo que la demo Streamlit del repositorio).
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import threading
import urllib.request
from dataclasses import asdict, replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from fastapi import FastAPI, HTTPException  # noqa: E402
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

from huaranga.motor.align import SCALE_LABELS, Weights, align, record_seq  # noqa: E402
from huaranga.motor.load import MEDIUM_URL, Cord, Record, load_records  # noqa: E402
from huaranga.motor.nulls import decoy_scores, empirical_p, null_scores  # noqa: E402
from huaranga.motor.protocol import MODELS, get_model  # noqa: E402
from huaranga.motor.sums import find_sum_relations, sum_depth  # noqa: E402

EXPECTED_SHA = "68e521b04b7e2b97e17e0615b3e3f497d7a3ba9e4dbf9a83e755535ba4128404"
RANKING = HERE.parents[1] / "lib" / "ranking.json"

app = FastAPI(title="Huaranga motor", docs_url="/api/py/docs", openapi_url="/api/py/openapi.json")
app.add_middleware(GZipMiddleware, minimum_size=1000)

_lock = threading.Lock()
_state: dict = {}


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _db_path() -> Path:
    for cand in (os.environ.get("HUARANGA_DB"), HERE.parents[2] / "data" / "quipus.sqlite",
                 Path("/tmp/quipus.sqlite")):
        if cand and Path(cand).exists():
            return Path(cand)
    target = Path("/tmp/quipus.sqlite")
    tmp = target.with_suffix(".part")
    urllib.request.urlretrieve(MEDIUM_URL, tmp)
    with open(tmp, "rb") as f:
        if f.read(16) != b"SQLite format 3\x00":
            tmp.unlink(missing_ok=True)
            raise RuntimeError("La descarga no es una base SQLite válida")
    tmp.replace(target)
    return target


def state() -> dict:
    with _lock:
        if not _state:
            p = _db_path()
            recs = load_records(p)
            _state.update(records={r.key: r for r in recs}, sha=_sha256(p), n=len(recs))
            rk = json.loads(RANKING.read_text(encoding="utf-8"))
            _state["ranking"] = rk["rows"]
        return _state


def _record(key: str) -> Record:
    rec = state()["records"].get(key)
    if rec is None:
        raise HTTPException(404, f"Registro desconocido: {key}")
    return rec


class WeightsIn(BaseModel):
    exact: float = Field(3.0, ge=0, le=10)
    approx: float = Field(1.0, ge=0, le=10)
    pair: float = Field(2.0, ge=0, le=10)
    color: float = Field(0.5, ge=0, le=10)
    boundary: float = Field(1.0, ge=0, le=10)
    tol: float = Field(0.25, ge=0, le=1)
    skip: float = Field(2.0, ge=0.1, le=10)

    def to_weights(self) -> Weights:
        return replace(Weights(), **self.model_dump())


class AlignIn(BaseModel):
    key: str
    model: str = "huanuco_canonico"
    weights: WeightsIn = WeightsIn()


class NullsIn(AlignIn):
    perms: int = Field(199, ge=19, le=999)
    seed: int = Field(2026, ge=0, le=10**9)


class RerankIn(BaseModel):
    model: str = "huanuco_canonico"
    weights: WeightsIn = WeightsIn()
    p_max: float = Field(0.01, gt=0, le=0.1)


class CustomCord(BaseModel):
    value: int | None = Field(None, ge=0, le=10**7)
    color: str | None = Field(None, max_length=12)
    group: int | None = None


class CustomIn(BaseModel):
    cords: list[CustomCord] = Field(min_length=2, max_length=400)
    model: str = "huanuco_canonico"
    weights: WeightsIn = WeightsIn()
    perms: int = Field(199, ge=19, le=999)
    seed: int = Field(2026, ge=0, le=10**9)


def _model(name: str):
    try:
        return get_model(name)
    except KeyError as e:
        raise HTTPException(422, str(e)) from e


def _pendant(c: Cord, j: int) -> dict:
    return {"j": j, "order": c.order, "value": c.value, "status": c.value_status, "color": c.color,
            "group": c.group_id, "children": len(c.children)}


def _alignment_payload(model, rec: Record, w: Weights, pad: int = 4) -> dict:
    a = align(model, rec, w)
    matches = [asdict(m) for m in a.matches]
    n = len(rec.pendants)
    if matches:
        lo = max(0, matches[0]["j"] - pad)
        hi = min(n, matches[-1]["j"] + pad + 1)
    else:
        lo, hi = 0, min(n, 30)
    return {
        "key": rec.key, "alias": rec.alias, "museum": rec.museum, "provenance": rec.provenance,
        "image_url": rec.image_url, "n_pendants": n, "score": a.score, "self_score": a.self_score,
        "norm": a.norm, "scale": a.scale, "scale_label": a.scale_label,
        "exact": a.count("exact"), "approx": a.count("approx"), "mismatch": a.count("mismatch"),
        "missing": a.count("missing"), "pairs": a.pairs, "coverage": a.coverage(model),
        "blocks": a.blocks_touched(), "matches": matches, "window": [lo, hi],
        "pendants": [_pendant(c, j) for j, c in enumerate(rec.pendants) if lo <= j < hi],
    }


def _hist(x: np.ndarray) -> list[float]:
    return [round(float(v), 3) for v in x]


@app.get("/api/py/health")
def health():
    s = state()
    return {"ok": True, "records": s["n"], "sha256": s["sha"], "verified": s["sha"] == EXPECTED_SHA,
            "python": sys.version.split()[0], "source": MEDIUM_URL}


@app.get("/api/py/models")
def models():
    out = {}
    for name, m in MODELS.items():
        out[name] = {
            "title": m.title, "source": m.source, "notes": list(m.notes), "total": m.total,
            "block_titles": m.block_titles,
            "cords": [{"service": c.service, "category": c.category, "block": c.block,
                       "value": c.value, "color": c.color,
                       "subsidiaries": [{"service": s, "value": v, "color": col}
                                        for s, v, col in c.subsidiaries]} for c in m.cords],
        }
    return out


@app.post("/api/py/align")
def do_align(req: AlignIn):
    rec = _record(req.key)
    model = _model(req.model)
    out = _alignment_payload(model, rec, req.weights.to_weights())
    rels = find_sum_relations(rec)
    out["sums"] = {"count": len(rels), "depth": sum_depth(rels),
                   "examples": [r.describe() for r in rels[:8]]}
    return out


@app.post("/api/py/nulls")
def do_nulls(req: NullsIn):
    rec = _record(req.key)
    model = _model(req.model)
    w = req.weights.to_weights()
    a = align(model, rec, w)
    cs = record_seq(rec)
    rng = np.random.default_rng(req.seed)
    n1 = null_scores(model, cs, req.perms, rng, w)
    n2 = decoy_scores(model, cs, req.perms, rng, w)
    return {"observed": a.score, "self_score": a.self_score, "perms": req.perms, "seed": req.seed,
            "n1": _hist(n1), "n2": _hist(n2),
            "p_n1": empirical_p(a.score, n1), "p_n2": empirical_p(a.score, n2)}


@app.post("/api/py/rerank")
def do_rerank(req: RerankIn):
    s = state()
    model = _model(req.model)
    w = req.weights.to_weights()
    rows = [r for r in s["ranking"] if r["evaluated"] and r["p"] is not None and r["p"] <= req.p_max]
    base5 = [r["key"] for r in s["ranking"] if r["evaluated"]][:5]
    res = []
    for r in rows:
        rec = s["records"].get(r["key"])
        if rec is None:
            continue
        a = align(model, rec, w)
        kinds = [None] * len(model.cords)
        for m in a.matches:
            kinds[m.i] = m.kind
        res.append({"kinds": kinds,"key": r["key"], "alias": r["alias"], "provenance": r["provenance"],
                    "tier": r["tier"], "evidencia": r["evidencia"], "base_rank": r["rank"],
                    "base_norm": r["norm"], "norm": a.norm, "scale_label": a.scale_label,
                    "exact": a.count("exact"), "pairs": a.pairs, "p": r["p"], "p_decoy": r["p_decoy"]})
    res.sort(key=lambda x: (x["tier"], -x["norm"]))
    top5 = [x["key"] for x in res[:5]]
    jac = len(set(top5) & set(base5)) / max(1, len(set(top5) | set(base5)))
    return {"candidates": res, "top5": top5, "base_top5": base5, "jaccard": jac}


@app.post("/api/py/custom")
def do_custom(req: CustomIn):
    """Laboratorio: el usuario escribe un quipu y el motor lo trata como un registro más."""
    model = _model(req.model)
    w = req.weights.to_weights()
    cords = []
    for i, c in enumerate(req.cords, start=1):
        status = "available" if c.value is not None else "no_knots"
        cords.append(Cord(f"LAB:{i}", 1, i, c.value, status, c.color or None,
                          "complete" if c.color else "absent", None, None,
                          c.group, None, label=None))
    rec = Record("LAB", 1, "LAB", "Quipu del laboratorio", None, None, None, cords, synthetic=True)
    out = _alignment_payload(model, rec, w, pad=len(cords))
    cs = record_seq(rec)
    rng = np.random.default_rng(req.seed)
    n1 = null_scores(model, cs, req.perms, rng, w)
    n2 = decoy_scores(model, cs, req.perms, rng, w)
    out.update(observed=out["score"], perms=req.perms, seed=req.seed, n1=_hist(n1), n2=_hist(n2),
               p_n1=empirical_p(out["score"], n1), p_n2=empirical_p(out["score"], n2),
               scales={str(k): v for k, v in SCALE_LABELS.items()})
    return out
