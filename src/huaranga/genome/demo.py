"""Render the self-contained overview and expandable candidate evidence."""

from html import escape

from .alignment import ROLES, WEIGHTS

CSS = """
:root{color-scheme:light;--paper:#f8f4eb;--ink:#1c2926;--green:#146b60;--muted:#525c56;--line:#d6d2c7}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{max-width:1060px;margin:auto;padding:48px 24px 70px}header{border-bottom:3px solid var(--green);padding-bottom:28px}
h1,h2,h3{font-family:Georgia,serif;font-weight:normal;line-height:1.14;margin:0 0 12px}h1{font-size:clamp(2.6rem,7vw,5rem);letter-spacing:-.06em}
h2{font-size:1.85rem}h3{font-size:1.27rem}p{margin:0 0 12px}.lead{font-size:1.1rem;max-width:65ch}.muted{color:var(--muted)}
section{margin-top:32px}.xref,summary{color:var(--green);font-weight:650}.xref{display:inline-block;margin-right:18px}
.metrics,.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin-top:18px}
.metric,.plate{background:#fffdf8;border:1px solid var(--line);padding:14px 18px}.metric strong{display:block;font:1.65rem Georgia,serif}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{padding:9px 10px;text-align:left;border-bottom:1px solid var(--line);white-space:nowrap}
th{color:var(--muted);font-weight:650}.boundary{background:#e7eee7}details{border-top:1px solid var(--line);padding:12px 0}summary{cursor:pointer}
summary::marker{color:#a7521d}.inside{padding:15px 0 9px}.plot{display:block;max-width:none}.axes{border-bottom:1px solid #6d7169}
code,small{color:var(--muted)}:focus-visible{outline:3px solid #a7521d;outline-offset:3px}ul{padding-left:20px}footer{margin-top:32px;border-top:1px solid var(--line);padding-top:12px}
"""


def _histogram(row):
    counts = row['null_histogram']
    bars = []
    axis_start, axis_width = 36, 530
    for i, count in enumerate(counts):
        width = axis_width / len(counts)
        height = 62 * count / max(counts)
        bars.append(f'<rect x="{axis_start + i * width:.1f}" y="{75 - height:.1f}" '
                    f'width="{width - 2:.1f}" height="{height:.1f}" fill="#a0b5ae"><title>{count}</title></rect>')
    observed = axis_start + axis_width * row['score']
    return ('<svg viewBox="0 0 590 109" width="590" style="max-width:100%" role="img" '
            'aria-label="Histograma nulo y similitud observada">' + ''.join(bars) +
            f'<path d="M{observed:.1f} 8 V76" stroke="#9a4119" stroke-width="2"/>'
            '<path d="M36 76 H566" stroke="#6d7169"/><g font-size="11" fill="#333">'
            '<text x="36" y="95">0</text><text x="288" y="95">0,5</text>'
            '<text x="566" y="95" text-anchor="end">1</text></g></svg>')


def _numbers(row):
    return ' · '.join(f'{role} = {total}' for role, total in zip(ROLES, row['components']))


def _candidate(row):
    ident = escape(row['quipu_id'])
    stat = row['stats']
    quality = row['quality']
    pred = row['prediction']
    losses = ' / '.join(f'{x:.4f}' for x in pred['loss']) if pred else 'Sin pares evaluables'
    motif = row['constant_pattern']
    triplet = ''
    if motif:
        values = motif['examples'][0]['values']
        total = values[motif['target_slot'] - 1]
        fixed = motif['constant']
        triplet = (f"<p>Resta recurrente en {motif['support']} de {motif['triplets']} grupos de tres. "
                   f"Una instancia es {total} − {fixed} = {total - fixed}. "
                   f"p = {motif['p_value']:.4f} · q BY = {motif['q_by']:.4f} en el barrido aritmético. "
                   f"p circular = {motif['p_circular']:.4f}.</p>")
    return f'''<details id="{ident}" {'open' if row['rank'] == 1 else ''}>
    <summary>#{row['rank']} · {ident} · {escape(', '.join(row['kh_ids']))}</summary>
    <div class="inside"><p>{escape(row['context'])} {escape(str(row['museum'] or ''))}</p>
    <p>{escape(_numbers(row))}.</p>{triplet}
    <div class="scroll" tabindex="0"><img class="plot" src="{row['svg']}" alt="Cuerdas de {ident} en orden registrado"></div>
    <p class="muted">Verde azulado, componentes estatales del alineamiento. Terracota, componentes locales.
    Línea discontinua, valor ausente. Arco morado, relación aritmética exacta. Las alturas representan el valor en escala logarítmica.</p>
    <p>{quality['n_aligned']} cuerdas alineadas. En las {quality['n_top']} colgantes de nivel 1,
    {quality['completeness']:.1%} tienen valor y {quality['color_completeness']:.1%} tienen color documentado.</p>
    <p>Pérdida predictiva fuera de la familia ({pred['pairs'] if pred else 0} pares). Estructura, color aditivo, bigrama, solo color: {losses}.</p>
    <p>Mejor de {stat['windows']} ventanas. p local {stat['p']:.4f} · q BY {stat['q_by']:.4f}.
    La línea terracota marca la similitud observada sobre {stat['permutations']} permutaciones.</p>
    {_histogram(row)}<p><a class="xref" href="{row['svg']}">SVG ampliable</a>
    <a class="xref" href="{row['svg'].replace('.svg', '.json')}">Identificadores de cuerdas y evidencia</a></p></div></details>'''


def build_demo(result):
    rows = []
    for row in result['top']:
        ident = escape(row['quipu_id'])
        rows.append(f'''<tr class="{'boundary' if row['rank'] == 5 else ''}"><td>{row['rank']}</td>
        <td><a class="xref" href="#{ident}">{ident}</a>{escape(', '.join(row['kh_ids']))}</td>
        <td>{row['score']:.4f}</td><td>{escape(row['provenance'])}</td><td>{row['state']} / {row['local']}</td>
        <td>{row['stats']['p']:.4f}</td><td>{row['stats']['q_by']:.4f}</td></tr>''')
    fifth, sixth = result['top'][4:6]
    delta = ''.join(f"<tr><td>{dimension}</td><td>{weight:.0%}</td>"
                    f"<td>{fifth['dimensions'][dimension]:.3f}</td><td>{sixth['dimensions'][dimension]:.3f}</td>"
                    f"<td>{weight * (fifth['dimensions'][dimension] - sixth['dimensions'][dimension]):+.4f}</td></tr>"
                    for dimension, weight in WEIGHTS.items())
    loss = result['prediction']['loss_family_mean']
    low, high = result['prediction']['bigram_gain_family_ci95']
    sum_test = result['arithmetic']['posterior_holdout']
    strict = result['arithmetic']['posterior_singleton_null']
    constants = result['constants']
    confirmed = [row for row in constants['supported'] if row['q_by'] < .05]
    n_families = len({row['family'] for row in confirmed})
    motif_links = ''.join(f"<li><a href=\"{row['svg']}\">{row['quipu_id']}</a> · constante {row['constant']} · "
                          f"{row['support']}/{row['triplets']} tripletas · q BY {row['q_by']:.4f} · "
                          f"p circular {row['p_circular']:.4f}</li>" for row in confirmed)
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1"><title>Huaranga · ranking arqueológico</title>
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath fill='%23146b60' d='M1 3h14v2h-3v9h-2V5H8v8H6V5H4v5H2V5H1z'/%3E%3C/svg%3E">
    <style>{CSS}</style></head><body><main><header><h1>Huaranga</h1>
    <p class="lead">Cinco quipus arqueológicos comparados cuerda por cuerda con la reconstrucción de Huánuco.</p>
    <div class="metrics"><div class="metric"><strong>2.000 + 1.880</strong>Bloques de QU1001</div>
    <div class="metric"><strong>{result['eligible']} de {result['record_count']}</strong>Fichas con una ventana evaluable</div>
    <div class="metric"><strong>{result['independent_ranked']}</strong>Familias representadas en el ranking</div></div></header>
    <section><h2>Ranking</h2><div class="scroll" tabindex="0"><table><thead><tr><th>#</th><th>Quipu</th><th>Similitud</th><th>Procedencia</th>
    <th>Bloques alineados</th><th>p local</th><th>q BY</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
    <p class="muted">Se elige una pieza por familia documentada. La significación se estima sobre el máximo de todas las ventanas de cada ficha y se corrige sobre todas las fichas evaluadas. Los valores q superiores a 0,05 dejan abiertos los paralelos de género.</p></section>
    <section><h2>Qué decide el quinto puesto</h2><p>{fifth['quipu_id']} supera a {sixth['quipu_id']} por {fifth['score'] - sixth['score']:.4f}.</p>
    <div class="scroll" tabindex="0"><table><thead><tr><th>Dimensión</th><th>Peso</th><th>{fifth['quipu_id']}</th>
    <th>{sixth['quipu_id']}</th><th>Diferencia ponderada</th></tr></thead><tbody>{delta}</tbody></table></div></section>
    <section><h2>Evidencia de las piezas</h2>{''.join(_candidate(row) for row in result['top'])}</section>
    <section><h2>Pruebas sobre el corpus</h2><div class="pair">
    <article class="plate"><h3>Restas con una constante</h3><p>{len(confirmed)} de {constants['tested_records']}
    fichas pasan q BY &lt; 0,05 en el barrido de tripletas. Las coincidencias pertenecen a {n_families} archivo
    documentado. La permutación conserva la distribución de cada posición de la tripleta.</p><ul>{motif_links}</ul></article>
    <article class="plate"><h3>Bigramas cromáticos</h3><p>{result['prediction']['pairs']:,} pares. Pérdida media por familia
    {loss[0]:.4f} con estructura, {loss[1]:.4f} al añadir cada color, {loss[2]:.4f} al añadir el bigrama y {loss[3]:.4f} con los colores marginales solos.</p>
    <p>Ganancia del bigrama, IC95% [{low:.4f}, {high:.4f}].</p></article>
    <article class="plate"><h3>Grupo seguido de una cuerda de suma</h3><p>{sum_test['observed_equal']} coincidencias, {sum_test['expected_equal']:.2f} esperadas por mezcla de valores, p = {sum_test['p_value']:.4f}.</p>
    <p>Al mezclar únicamente los valores de cuerdas individuales, se esperan {strict['expected_equal']:.2f} coincidencias y p = {strict['p_value']:.4f}.</p></article></div></section>
    <footer><a class="xref" href="experimentos.json">Resultados reproducibles</a><a class="xref" href="top5.md">Fichas en Markdown</a>
    <a class="xref" href="ranking.csv">Ranking por ficha</a><a class="xref" href="https://hackatonquipu.com/bases#ficha-huanuco">Bases oficiales</a></footer>
    </main><script>document.querySelectorAll('a[href^="#"]').forEach(link => link.addEventListener('click', () =>
    {{const section=document.querySelector(link.getAttribute('href')); if (section) section.open=true;}}));
    </script></body></html>'''
