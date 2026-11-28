"""Local visual evidence for candidate protocols and their uncertainty."""

from html import escape
import json

import numpy as np

from .genome.render import reconstruction
from .reverse_report import LABELS, _table


def _histogram(draws, observed):
    data = [float(x) for x in draws]
    lo, hi = min(data + [observed]), max(data + [observed])
    bins = np.linspace(lo, hi + max(.004, .01 * (hi - lo)), 15)
    counts, edges = np.histogram(draws, bins=bins)
    width = 37
    bars = ''.join(f'<rect x="{i * width + 33}" y="{90 - h}" width="{width - 2}" height="{h}" fill="#96b4a9"/>'
                   for i, count in enumerate(counts) if (h := int(72 * count / max(counts))))
    x = 33 + len(counts) * width * (observed - lo) / (edges[-1] - lo)
    return (f'<svg viewBox="0 0 590 120" width="590" style="max-width:100%" role="img" '
            f'aria-label="Distribución nula del quinto puesto y valor observado">{bars}'
            f'<path d="M{x:.2f} 11 V90" stroke="#943657" stroke-width="3"/>'
            f'<text x="33" y="112" font-size="12">{lo:.3f}</text>'
            f'<text x="545" y="112" font-size="12">{hi:.3f}</text></svg>')


def _card(row, out, records, open_card=False, exact=False):
    qid, rid = row['quipu_id'], row['record_index']
    record = records[qid, rid]
    info = row['strict_evidence'] if exact else row['evidence']
    a, b, c, x, y, z = info['groups']
    anchors = [(a, x), (c, z)]
    links = [tuple(record.cord(cid) for cid in (left['cords'][0]['cord_id'], right['cords'][0]['cord_id']))
             for left, right in anchors if left['total'] == right['total']]
    raw_svg, boxes = reconstruction(record, None, links)
    stroke = {'A': '#12675b', 'B': '#b36327'}
    highlights = []
    for i, unit in enumerate(info['groups']):
        role = 'A' if i < 3 else 'B'
        for cord in unit['cords']:
            cx, cy, w, h = boxes[cord['cord_id']]
            highlights.append(f'<rect x="{cx}" y="{cy}" width="{w}" height="{h}" '
                              f'fill="{stroke[role]}" fill-opacity=".22" rx="2" pointer-events="none"/>')
    # Keep the renderer's catalogue cords and add highlighted memberships.
    svg = raw_svg.replace('</svg>', ''.join(highlights) + '</svg>')
    name = f'{qid}-{rid}' + ('-motivo' if exact else '')
    (out / f'{name}.svg').write_text(svg, encoding='utf8')
    (out / f'{name}.json').write_text(json.dumps({**row, 'shown_evidence': info}, ensure_ascii=False, indent=2), encoding='utf8')
    roles = ('A inicio', 'A intermedio', 'A cierre', 'B inicio', 'B intermedio', 'B cierre')
    groups = _table(('Rol candidato', 'Grupo de catálogo', 'Suma observada', 'Posiciones', 'Cuerdas'),
                    ((role, unit['group_id'], unit['total'], ', '.join(str(c['recorded_order']) for c in unit['cords']),
                      ', '.join(c['cord_id'] for c in unit['cords'])) for role, unit in zip(roles, info['groups'])))
    checks = ', '.join(label.replace('_', ' ') for label, ok in info['checks'].items() if not ok)
    provenance = escape(row['provenance'] or 'procedencia desconocida')
    original = ' · '.join(f'<a href="https://www.khipufieldguide.com/catalog/{escape(k, quote=True)}.html">{escape(k)}</a>'
                            for k in row['kh_ids'] if k.startswith('KH'))
    values = [g['total'] for g in info['groups']]
    state_names = {'state': 'estatal', 'local': 'local'}
    title = f"{qid} · motivo exacto" if exact else f"{qid} · {row['scores']['protocolo']:.4f}"
    skipped = ', '.join(str(g['group_id']) for g in info['skipped']) or 'ninguno'
    return f'''<details id="{name}" {'open' if open_card else ''}>
<summary>{title} · {provenance}</summary>
<p>{original} · <a href="{name}.json">IR y evidencias</a> · <a href="{name}.svg">SVG ampliable</a></p>
<div class="scroll" tabindex="0"><img src="{name}.svg" alt="Orden registrado y seis grupos del protocolo en {qid}"></div>
<p>Verde, bloque A. Ámbar, bloque B. Arcos morados, igualdad exacta entre anclas.</p>
<pre>A = AGRUPAR({values[0]}, {values[1]}, {values[2]}) → {sum(values[:3])}
B = AGRUPAR({values[3]}, {values[4]}, {values[5]}) → {sum(values[3:])}
Comparador QU1001 · A ↔ {state_names[info['reference_assignment']['A']]} · B ↔ {state_names[info['reference_assignment']['B']]}</pre>
{groups}
<p>El cierre aporta {values[2] / sum(values[:3]):.2%} del bloque A y {values[5] / sum(values[3:]):.2%} del bloque B.
En QU1001 los cierres aportan 25,00 % y 26,60 %, respectivamente, para los bloques estatal y local.</p>
<p>Excepciones a las relaciones de Huánuco: {escape(checks or 'ninguna de las cinco comprobaciones')}.
Grupos omitidos entre los componentes: {escape(skipped)}. Quedan {info['unassigned_groups']} grupos y
{info['unassigned_cords_level1']} cuerdas de nivel 1 fuera de la explicación. La ficha tiene
{row['unknown_value_cords']} valores de nivel 1 ausentes.</p>
<p>{row['windows']} alineamientos evaluables. Disposición {escape(info['layout'].replace('_', ' '))}. Penalización {info['penalty']:.3f}.</p></details>'''


def write_report(out, data, records):
    out.mkdir(parents=True, exist_ok=True)
    (out / 'experimentos.json').write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf8')
    ranked = data['leading']
    rows = [(i, row['quipu_id'], row['provenance'] or 'Desconocida', f"{row['scores']['protocolo']:.4f}",
             f"{row['validation']['paquetes_de_seis']['joint_null_max_p']:.3f}")
            for i, row in enumerate(ranked, start=1)]
    cut = _table(('Puesto', 'Pieza', 'Procedencia', 'Similitud', 'p máximo del corpus'), rows)
    fifth, sixth = ranked[4:6]
    compared = _table(('Dimensión', fifth['quipu_id'], sixth['quipu_id'], 'Diferencia'),
                      ((k, f'{x:.3f}', f'{y:.3f}', f'{x - y:+.3f}') for k, x in fifth['evidence']['dimensions'].items()
                       if (y := sixth['evidence']['dimensions'][k]) >= 0))
    nulls = _table(('Nulo', 'Resultado', 'Observado', 'Media nula', 'p Holm'),
                   ((null.replace('_', ' '), kind.replace('_', ' '), f"{item['observed']:.3f}",
                     f"{item['null_mean']:.3f}", f"{item['p_holm']:.3f}")
                    for null, results in data['nulls'].items() for kind, item in results.items() if 'p_holm' in item))
    covered = data['coverage']
    sens = _table(('Política', 'Top 5', 'Coinciden con la variante principal'),
                  ((name.replace('_', ' '), ', '.join(row['top'][:5]), row['overlap'])
                   for name, row in data['policy_rankings'].items()))
    exp = _table(('Prueba', 'Síntesis MDL', 'Detector simple'),
                 ((LABELS[name], f"{fit['PROGRAMA_MDL']['hits']}/{fit['n']}",
                   f"{fit['REGLA_SIN_GUARDA']['hits']}/{fit['n']}")
                  for name, fit in data['expression_baselines'].items()))
    serial = data['nulls']['paquetes_de_seis']['protocolo']
    cards = ''.join(_card(row, out, records, open_card=i in (0, 4)) for i, row in enumerate(ranked))
    old_rows = [item['protocol'] for item in data['original_candidates'] if item['protocol'] is not None]
    existing = ', '.join(data['original_top'][:5])
    old_cards = ''.join(_card(row, out, records) for row in old_rows if row['quipu_id'] not in {r['quipu_id'] for r in ranked})
    exact_cards = ''.join(_card(row, out, records, open_card=True, exact=True) for row in data['strict'])
    coverage = _table(('Causa de exclusión', 'Fichas'), ((k.replace('_', ' '), v) for k, v in covered['exclusions'].items()))
    focal_context = ('<p>En KH0218, los cierres elegidos caen en una serie de 19 cuerdas con valor 2 documentada por '
                     'los Ascher. Las dos ventanas comparten sus cuatro anclas. '
                     '<a href="https://www.khipufieldguide.com/catalog/KH0218.html">Ficha y notas de catálogo</a>.</p>'
                     if any(row['quipu_id'] == 'QU0212' for row in data['strict']) else '')
    missing = _table(('Pieza', 'Retienen el puntaje del sexto', 'Ficha sin ventana'),
                     ((row['quipu_id'], f"{sum(s is not None and s >= sixth['scores']['protocolo'] for s in scores)}/{len(scores)}",
                       f'{scores.count(None)}/{len(scores)}')
                      for row in ranked if (scores := [trial['score'] for trial in row.get('missing_group_sensitivity', [])])))
    html = f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,">
<title>Huaranga · Protocolos de organización</title><style>
*{{box-sizing:border-box}} body{{margin:0;background:#f8f4eb;color:#22302a;font:16px/1.5 system-ui,sans-serif}}
main{{max-width:1080px;margin:auto;padding:36px 22px 52px}} header{{border-bottom:3px solid #14685d;padding-bottom:18px}}
h1,h2{{font:normal 1.75rem Georgia,serif;line-height:1.18}}h1{{font-size:clamp(2.25rem,7vw,4rem);margin:.25em 0}}
a,summary{{color:#135d53}}summary{{cursor:pointer;font-weight:650}}details{{border-top:1px solid #d5d3c6;padding:10px 0}}
.scroll,pre{{overflow:auto}}pre{{background:#ebeee5;padding:12px}}p{{margin:9px 0}}section{{margin:27px 0}}
table{{border-collapse:collapse;width:100%;font-size:.89rem;font-variant-numeric:tabular-nums}}
td,th{{padding:7px 10px;text-align:left;border-bottom:1px solid #d5d3c6;white-space:nowrap}}
:focus-visible{{outline:2px solid #943657;outline-offset:2px}}
</style></head><body><main><header><a href="../index.html">← Ranking de Genome Engine</a><h1>Protocolos de organización</h1>
<p>Dos bloques de tres componentes, dos anclas compartidas y un tramo que puede variar. Comparación exploratoria con QU1001.</p></header>
<section><h2>Candidatos del experimento</h2><p>{covered['eligible_pieces']} quipus de {covered['families']} familias aportaron {covered['windows']:,} alineamientos evaluables.
Coinciden {data['original_overlap']} de los cinco primeros de Genome Engine.</p>{cut}
<details><summary>Cobertura y faltantes</summary>{coverage}</details></section>
<section><h2>Corte entre quinto y sexto</h2>{compared}<p>Penalizaciones por geometría y saltos: {fifth['evidence']['penalty']:.3f} y {sixth['evidence']['penalty']:.3f}, respectivamente.</p></section>
<section><h2>Fichas y correspondencias</h2>{cards}</section>
<section><h2>Coincidencias exactas del patrón</h2>{exact_cards or '<p>La búsqueda no encontró coincidencias exactas.</p>'}{focal_context}</section>
<section><h2>Candidatos del ranking de Genome Engine</h2><p>{existing}.</p>{old_cards}</section>
<section><h2>Verificación estadística</h2>{nulls}<p>El histograma muestra el quinto puesto bajo permutaciones de paquetes de seis.
La línea morada marca el quinto observado. El motivo exacto apareció en {len(data['strict'])} familias.</p>
{_histogram(serial['null'], serial['observed'])}
<p>La tabla aplica Holm a nueve contrastes. Los valores p máximos de las fichas usan el mejor candidato simulado del corpus bajo el nulo global correspondiente.</p></section>
<section><h2>Estabilidad</h2>{sens}</section>
<section><h2>Ocultar un grupo del alineamiento</h2>{missing}<p>Cada ficha vuelve a optimizar su ventana. El umbral es el sexto observado y se mantienen fijas las demás fichas.</p></section>
<section><h2>Predicción de valores con expresiones</h2>{exp}</section>
<section><h2>Alcance de la evidencia</h2><p>Los valores y grupos son observaciones de catálogo. Las asignaciones de rol son hipótesis de estructura.
El significado histórico y la pertenencia a un género común requieren evidencia adicional.</p>
<p><a href="experimentos.json">Experimentos y evidencia completa</a> · <a href="https://hackatonquipu.com/bases#ficha-huanuco">Ficha oficial de Huánuco</a></p></section>
</main></body></html>'''
    (out / 'index.html').write_text(html, encoding='utf8')
    print(out.resolve() / 'index.html')
