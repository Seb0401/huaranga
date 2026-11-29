"""Demo Huaranga — Streamlit.

    streamlit run app/app.py

Requiere data/quipus.sqlite y, para el ranking, haber corrido `python -m huaranga.motor.run`.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from huaranga.motor.align import Weights, align, record_seq  # noqa: E402
from huaranga.motor.draw import record_svg, window_for  # noqa: E402
from huaranga.motor.load import ensure_db, load_records  # noqa: E402
from huaranga.motor.nulls import decoy_scores, empirical_p, null_scores  # noqa: E402
from huaranga.motor.protocol import MODELS, get_model  # noqa: E402
from huaranga.motor.run import _sha256  # noqa: E402
from huaranga.motor.sums import find_sum_relations, sum_depth  # noqa: E402

st.set_page_config(page_title="Huaranga · Quipu de Huánuco", page_icon="🪢", layout="wide")


@st.cache_resource
def records():
    for cand in (ROOT / "data" / "quipus.sqlite", ROOT / "quipus.sqlite"):
        if cand.exists():
            return load_records(cand), _sha256(cand)
    with st.spinner("Descargando la edición Medium desde github.com/open-quipu/quipus…"):
        path = ensure_db(ROOT / "data" / "quipus.sqlite")
        return load_records(path), _sha256(path)


@st.cache_data
def ranking(model_name: str):
    p = ROOT / "results" / "motor" / model_name / "ranking.csv"
    if not p.exists():
        return None, {}, {}
    det = ROOT / "results" / "motor" / model_name / "alignments.json"
    meta = ROOT / "results" / "motor" / model_name / "meta.json"
    return (pd.read_csv(p), json.loads(det.read_text(encoding="utf-8")) if det.exists() else {},
            json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {})


def svg(html: str):
    st.markdown(f'<div style="overflow-x:auto">{html}</div>', unsafe_allow_html=True)


recs, db_sha = records()
by_key = {r.key: r for r in recs}

st.sidebar.title("🪢 Huaranga")
st.sidebar.caption("El Quipu de Huánuco (1549) como consulta sobre el corpus Open Quipu")
model_name = st.sidebar.selectbox("Modelo", list(MODELS), format_func=lambda k: MODELS[k].title)
model = get_model(model_name)
df, detail, meta = ranking(model_name)
if meta:
    st.sidebar.caption(f"Resultados: {meta.get('generated')} · {meta.get('perms')} perm. "
                       f"(refinado {meta.get('refine')}) · semilla {meta.get('seed')}")
    if meta.get("db_sha256") == db_sha:
        st.sidebar.success(f"Base verificada · sha256 {db_sha[:12]}…", icon="✅")
    else:
        st.sidebar.warning("La base cargada no coincide con la usada para los resultados "
                           f"(esperado {meta.get('db_sha256', '')[:12]}…, cargado {db_sha[:12]}…). "
                           "Vuelva a correr `python -m huaranga.motor.run`.")
st.sidebar.markdown("[Código](https://github.com/Seb0401/huaranga) · "
                    "[Datos: Open Quipu](https://github.com/open-quipu/quipus)")

tab_rank, tab_ficha, tab_modelo, tab_pesos, tab_val = st.tabs(
    ["Ranking", "Ficha de evidencia", "Modelo", "Pesos en vivo", "Validación"])

# ------------------------------------------------------------------ Ranking
with tab_rank:
    st.header("¿Qué quipus reproducen el género de Huánuco?")
    if df is None:
        st.warning("No hay resultados. Corre `python -m huaranga.motor.run` primero.")
    else:
        ev = df[df.evaluated.astype(bool)]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Registros evaluados", len(ev))
        c2.metric("p N1 ≤ 0.01", int((ev.p <= 0.01).sum()), f"esperados por azar: {0.01 * len(ev):.1f}",
                  delta_color="off")
        c3.metric("Rechazan N1 (q ≤ 0.05)", int(ev.significant.sum()), "género decimal", delta_color="off")
        c4.metric("Rechazan N1 y N2", int(((ev.p <= 0.01) & (ev.p_decoy <= 0.05)).sum()),
                  "orden de Huánuco", delta_color="off")
        st.info("**N1** pregunta si el orden de los valores del quipu es casual (género amplio de "
                "registro decimal). **N2** pregunta si el orden *de Huánuco* encaja mejor que órdenes "
                "alternativos del mismo modelo (protocolo específico). Un hallazgo serio debe pasar ambos.")
        show = ev[["rank", "evidencia", "key", "alias", "provenance", "n_pendants", "scale_label",
                   "norm", "exact", "pairs", "blocks", "span_from", "span_to", "p", "q", "p_decoy",
                   "z", "n_sums"]]
        st.dataframe(show, hide_index=True, width='stretch', height=520,
                     column_config={"norm": st.column_config.ProgressColumn(
                         "puntaje", min_value=0, max_value=1, format="%.3f")})
        fig = go.Figure(go.Histogram(x=ev.p, nbinsx=20, marker_color="#8b4a2b"))
        fig.add_hline(y=len(ev) / 20, line_dash="dash", annotation_text="esperado si todo fuera azar")
        fig.update_layout(title="Distribución de valores p (exceso a la izquierda = señal real)",
                          xaxis_title="p", yaxis_title="registros", height=320)
        st.plotly_chart(fig, width='stretch')

# ------------------------------------------------------------------ Ficha
with tab_ficha:
    options = list(df[df.evaluated.astype(bool)].key) if df is not None else sorted(by_key)
    key = st.selectbox("Registro", options, format_func=lambda k: f"{k} · {by_key[k].alias or ''}")
    rec = by_key[key]
    a = align(model, rec)
    row = df[df.key == key].iloc[0] if df is not None else None
    st.header(f"{rec.key} · {rec.alias or ''}")
    st.caption(f"{rec.museum or '—'} · procedencia: {rec.provenance or '—'}")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Puntaje (0–1)", f"{a.norm:.3f}")
    c2.metric("Escala", a.scale_label)
    c3.metric("Exactas / pares", f"{a.count('exact')} / {a.pairs}")
    if row is not None and not pd.isna(row.get("p")):
        c4.metric("p N1 (valores barajados)", f"{row.p:.4f}", f"q = {row.q:.4f}", delta_color="off")
        c5.metric("p N2 (modelos señuelo)", f"{row.p_decoy:.4f}", f"{int(row.n_decoys)} señuelos",
                  delta_color="off")
        st.markdown(f"**Nivel de evidencia:** {row.evidencia}")
    matches = [asdict(m) for m in a.matches]
    st.subheader("Alineamiento con el modelo")
    win = window_for(matches, len(rec.pendants))
    svg(record_svg(rec, matches, win, title=f"{rec.key} — colgantes #{win[0] + 1}–#{win[1]}"))
    with st.expander("Modelo de referencia", expanded=False):
        svg(record_svg(model.to_record(), [dict(j=i, kind="exact", service=c.service,
                                                model_value=c.value) for i, c in enumerate(model.cords)],
                       title=model.title))
    if matches:
        mt = pd.DataFrame(matches)[["service", "category", "model_value", "corpus_order",
                                    "corpus_value", "scaled_value", "corpus_color", "kind", "pair"]]
        st.dataframe(mt, hide_index=True, width='stretch')
    left, right = st.columns(2)
    with left:
        st.subheader("¿Podría ser casualidad?")
        null = detail.get(key, {}).get("null")
        decoy = detail.get(key, {}).get("decoy")
        if (null is None or decoy is None) and st.button("Calcular nulos (999 permutaciones c/u)"):
            rng = np.random.default_rng(0)
            null = null_scores(model, record_seq(rec), 999, rng).tolist()
            decoy = decoy_scores(model, record_seq(rec), 999, rng).tolist()
        if null is not None and decoy is not None:
            fig = go.Figure()
            fig.add_trace(go.Histogram(x=null, nbinsx=40, marker_color="#bbb", opacity=0.75,
                                       name="N1: valores del quipu barajados"))
            fig.add_trace(go.Histogram(x=decoy, nbinsx=40, marker_color="#c58a12", opacity=0.6,
                                       name="N2: modelos señuelo"))
            fig.add_vline(x=a.score, line_color="#1f8a4c", line_width=3,
                          annotation_text=f"Huánuco: p N1={empirical_p(a.score, np.array(null)):.4f}, "
                                          f"p N2={empirical_p(a.score, np.array(decoy)):.4f}")
            fig.update_layout(height=340, barmode="overlay", xaxis_title="puntaje de alineamiento",
                              yaxis_title="réplicas", legend=dict(orientation="h", y=-0.3))
            st.plotly_chart(fig, width='stretch')
            st.caption("Gris: el mismo quipu con sus valores barajados. Ámbar: el quipu real contra "
                       "versiones del modelo con sus servicios en otro orden. Si la línea verde queda "
                       "dentro de la nube ámbar, el parecido es genérico y no específico de Huánuco.")
    with right:
        st.subheader("Contabilidad explícita (sumas)")
        rels = find_sum_relations(rec)
        st.write(f"{len(rels)} relaciones de suma · profundidad {sum_depth(rels)}")
        for r_ in rels[:12]:
            st.code(r_.describe(), language=None)
        if rec.image_url:
            st.markdown(f"[Ficha visual en Khipu Field Guide]({rec.image_url})")

# ------------------------------------------------------------------ Modelo
with tab_modelo:
    st.header(model.title)
    st.caption(model.source)
    svg(record_svg(model.to_record(), [dict(j=i, kind="exact", service=c.service, model_value=c.value)
                                       for i, c in enumerate(model.cords)]))
    cols = st.columns(2)
    with cols[0]:
        st.subheader("Bloques")
        st.dataframe(pd.DataFrame([dict(bloque=model.block_titles.get(b, b), cuerdas=len(i), suma=s)
                                   for b, i, s in model.blocks()]), hide_index=True)
    with cols[1]:
        st.subheader("Categorías")
        st.dataframe(pd.DataFrame([dict(categoría=c, cuerdas=len(i), suma=s)
                                   for c, i, s in model.categories()]), hide_index=True)
    st.subheader("Firma que busca el motor")
    st.markdown("""
- **Valores a escala decimal**: el reparto puede estar registrado en huarangas (1:1), pachacas (1/10)…
  Se prueba cada escala y se queda la mejor.
- **Pares iguales adyacentes** (400·400, 150·150, 200·200, 40·40, 500·500): relación invariante de escala.
- **Continuidad de color** respecto de la cuerda anterior (bloques de color = categorías).
- **Límites de grupo** coincidentes con los bloques del modelo.
- **Vacío ≠ cero**: una cuerda sin nudos nunca suma ni resta valor.
""")
    for n in model.notes:
        st.info(n)

# ------------------------------------------------------------------ Pesos
with tab_pesos:
    st.header("¿El top 5 depende de nuestras decisiones?")
    st.caption("Mueve los pesos: el ranking de los candidatos (p N1 ≤ 0.01) se recalcula en vivo, conservando su nivel de evidencia.")
    d = Weights()
    c = st.columns(4)
    w = replace(d,
                exact=c[0].slider("Valor exacto", 0.0, 6.0, d.exact, 0.5),
                approx=c[0].slider("Valor aproximado", 0.0, 3.0, d.approx, 0.25),
                pair=c[1].slider("Par igual", 0.0, 4.0, d.pair, 0.5),
                color=c[1].slider("Relación de color", 0.0, 2.0, d.color, 0.25),
                boundary=c[2].slider("Límite de grupo", 0.0, 3.0, d.boundary, 0.25),
                tol=c[2].slider("Tolerancia relativa", 0.0, 0.5, d.tol, 0.05),
                skip=c[3].slider("Costo de salto", 0.5, 5.0, d.skip, 0.5))
    if df is not None:
        cand = df[df.p <= 0.01]
        res = [dict(key=k, tier=t, norm=align(model, by_key[k], w).norm) for k, t in zip(cand.key, cand.tier)]
        new = pd.DataFrame(res).sort_values(["tier", "norm"], ascending=[True, False]).head(10)
        base5 = set(df[df.evaluated.astype(bool)].key.head(5))
        new["en top 5 base"] = new.key.isin(base5)
        jac = len(set(new.key.head(5)) & base5) / len(set(new.key.head(5)) | base5)
        st.metric("Estabilidad del top 5 (Jaccard)", f"{jac:.2f}")
        st.dataframe(new, hide_index=True, width='stretch')

# ------------------------------------------------------------------ Validación
with tab_val:
    p = ROOT / "results" / "motor" / model_name / "validacion.md"
    if p.exists():
        st.markdown(p.read_text(encoding="utf-8"))
    else:
        st.info("Corre `python -m huaranga.motor.validate` para generar controles positivos, "
                "calibración y sensibilidad.")
