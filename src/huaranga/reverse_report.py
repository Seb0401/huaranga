"""Local companion report for the arithmetic reconstruction experiment."""

from html import escape
import json
from pathlib import Path

from .genome.render import reconstruction


LABELS = {'fuera_de_inkawasi': 'Familias fuera de Inkawasi',
          'quipu_retenido_en_inkawasi': 'QU0491 retenido dentro de Inkawasi',
          'tramo_final_qu0491': 'Mitad final de QU0491'}


def _table(headers, rows):
    head = ''.join(f'<th scope="col">{escape(head)}</th>' for head in headers)
    body = ''.join('<tr>' + ''.join(f'<td>{escape(str(v))}</td>' for v in row) + '</tr>' for row in rows)
    return f'<div class="scroll" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def write_report(out: Path, result: dict, record, ir: dict):
    focus = result['tests']['quipu_retenido_en_inkawasi']
    supported = [row for row in focus['verification'] if row['prediction'] == row['values'][1]]
    links = [tuple(record.cord(cid) for cid in row['cord_ids']) for row in supported]
    svg, boxes = reconstruction(record, None, links)
    for row in focus['verification']:
        row['svg_boxes'] = [boxes.get(cid) for cid in row['cord_ids']]
    (out / 'QU0491.svg').write_text(svg, encoding='utf-8')
    for name, payload in (('experimentos.json', result), ('QU0491-ir.json', ir)):
        (out / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')

    programs = _table(('Programa', 'Bits de modelo', 'Bits totales', 'Aciertos de ajuste'),
                      ((m['program'], f"{m['model_bits']:.1f}", f"{m['bits']:.1f}", m['train_hits'])
                       for m in focus['top_programs']))
    verification = _table(('Posiciones', 'Visible', 'Predicción', 'Valor revelado', 'Verificación', 'Identificadores'),
                          (('–'.join(map(str, row['positions'])), f"{row['values'][0]} · {row['values'][2]}",
                             row['prediction'] if row['prediction'] is not None else 'Incógnita', row['values'][1],
                             'Excepción' if row['prediction'] not in (None, row['values'][1]) else
                             'Coincide' if row['prediction'] is not None else 'Sin regla aplicable',
                             ', '.join(row['cord_ids'])) for row in focus['verification']))
    examples = _table(('Posiciones', 'Valores', 'Identificadores'),
                      (('–'.join(map(str, row['positions'])), ' · '.join(map(str, row['values'])), ', '.join(row['cord_ids']))
                       for row in focus.get('support', [])))
    operands = _table(('Valor de la tercera cuerda', 'Aciertos', 'Casos'),
                      ((value, row['exact_arithmetic'], row['examined']) for value, row in focus['by_third_value'].items()))
    by_assay = _table(('Prueba', 'Familias', 'N', 'Frecuencia', 'Constante Genome', 'Regla simple', 'MDL', 'q circular'),
                      ((LABELS[key], len(item['test_families']), item['test'],
                        *(item['methods'][method]['hits'] for method in (
                            'FRECUENCIA', 'CONSTANTE_GENOME', 'REGLA_SIN_GUARDA', 'PROGRAMA_MDL')),
                        f"{item['q_by_circular']:.4f}") for key, item in result['tests'].items() if item['test']))
    names = tuple(result['historical_reference']['operations'])
    comparisons = [('QU1001 · referencia moderna', result['historical_reference']['operations'])]
    comparisons.extend((f"{r['ranking_position']} · {r['quipu_id']}", r['operations']) for r in result['top5'])
    comparison = _table(('Ficha', *names), ((label, *(len(ops[n]) for n in names)) for label, ops in comparisons))
    chosen = escape(focus['methods']['PROGRAMA_MDL']['program'])
    html = f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Huaranga · Reconstrucción de QU0491</title><link rel="icon" href="data:,"><style>
*{{box-sizing:border-box}} body{{margin:0;background:#f8f5ed;color:#22302a;font:16px/1.55 system-ui,sans-serif}}
main{{max-width:1060px;margin:auto;padding:36px 22px 56px}} h1,h2{{font:normal 2rem Georgia,serif;line-height:1.16}}
h1{{font-size:clamp(2.2rem,6vw,4rem);margin:.2em 0}} h2{{font-size:1.65rem;margin-top:0}} section{{margin-top:24px}}
header{{border-bottom:3px solid #176658;padding-bottom:16px}} a{{color:#135d53}} .grid{{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))}}
article{{padding:15px;background:#fffdf8;border:1px solid #d7d3c8;min-width:0}} pre{{padding:13px;background:#e4eee8;overflow:auto}}
.scroll{{overflow:auto}} table{{width:100%;border-collapse:collapse;font-size:.88rem;font-variant-numeric:tabular-nums}}
td,th{{padding:7px 10px;border-bottom:1px solid #d7d3c8;white-space:nowrap;text-align:left}} details{{margin-top:14px}}
summary{{cursor:pointer;color:#135d53;font-weight:650}} :focus-visible{{outline:2px solid #9d5526;outline-offset:2px}}
</style></head><body><main><header><a href="../index.html">← Ranking de Genome Engine</a>
<h1>Reconstrucción de QU0491</h1><p>Ficha arqueológica KH0506 · Inkawasi. La predicción usa las cuerdas exteriores para reconstruir la segunda.</p></header>
<section class="grid"><article><h2>Observación de catálogo</h2><p>{len(ir['cords'])} cuerdas y {len(ir['top_level_runs'])} segmentos de nivel 1.</p>
<p><a href="https://www.khipufieldguide.com/catalog/KH0506.html">Ficha original de Khipu Field Guide</a> ·
<a href="QU0491-ir.json">Representación intermedia</a></p></article>
<article><h2>Inferencia matemática</h2><pre><code>{chosen}</code></pre>
<p>Aprendida en otras piezas de Inkawasi. Se evaluaron aciertos, excepciones y casos sin regla aplicable en QU0491.</p></article></section>
<section><h2>Vista estructural</h2><div class="scroll" tabindex="0"><img src="QU0491.svg" alt="Orden de cuerdas de QU0491 con arcos en predicciones exactas"></div>
<p>Los arcos marcan los grupos cuyo valor oculto recuperó la regla. La altura representa el valor en escala logarítmica.</p></section>
<section><h2>Programas y evidencias</h2>{programs}
<details><summary>Cuerdas que sustentan el ajuste</summary>{examples}</details>
<details open><summary>Comprobar aciertos, excepciones e incógnitas</summary>{verification}</details>
<details><summary>Aciertos por valor de la tercera cuerda</summary>{operands}</details></section>
<section><h2>Pruebas con valores ocultos</h2>{by_assay}<p>Las dos pruebas dentro de Inkawasi comparten contexto arqueológico. Los valores q corrigen los seis contrastes.</p></section>
<section><h2>Operaciones observables en los candidatos y Huánuco</h2>{comparison}
<p>QU1001 es una reproducción moderna basada en la visita de 1549. Sus dos totales calculados son 2.000 y 1.880. Las coincidencias de la tabla son relaciones numéricas.</p></section>
<section><h2>Hipótesis histórica abierta</h2><p>La lectura como recuento, registro paralelo o ajuste administrativo requiere corroboración contextual.</p>
<h2>Comprobaciones reproducibles</h2><p>Los valores revelados, aciertos y errores se conservan en los registros de prueba, con identificadores de cuerda y semilla.</p>
<p><a href="experimentos.json">Experimentos y evidencias</a> · <a href="ir.ndjson">IR local del corpus</a></p></section></main></body></html>'''
    (out / 'index.html').write_text(html, encoding='utf-8')
    print(out.resolve() / 'index.html')
