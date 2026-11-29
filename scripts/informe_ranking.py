"""Escribe los resultados derivados y la evidencia local del análisis."""

import csv
import json
from collections import Counter, defaultdict
from itertools import pairwise

import numpy as np


SECTION_NAMES = ("E1", "E2", "L1", "L2", "E3", "L3")
STATE = (0, 1, 4)
LOCAL = (2, 3, 5)
TIE_TOLERANCE = 1e-12


def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def write_md(path, lines):
    path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")


def sums_of(hit, sections):
    return [sum(cord.value for cord in hit.window[start:stop]) for start, stop in sections]


def cuts_of(hit):
    return tuple(
        i for i, (left, right) in enumerate(pairwise(hit.window), 1)
        if left.group and left.group > 0 and right.group and right.group > 0 and left.group != right.group
    )


def group_spacings(hit):
    spacings = {}
    for cord in hit.window:
        if cord.group and cord.group > 0:
            spacings.setdefault(cord.group, set())
            if cord.spacing is not None:
                spacings[cord.group].add(cord.spacing)
    return [
        f"`{group}` ({', '.join(f'{value:g} cm' for value in sorted(values)) if values else 'sin medida'})"
        for group, values in spacings.items()
    ]


def ref_cuts_hit(hit, signature):
    return sorted(set(cuts_of(hit)).intersection(signature.cuts))


def ordinal_span(hit):
    return f"{hit.window[0].order}–{hit.window[-1].order}"


def show_positions(positions):
    return ", ".join(map(str, positions)) or "—"


def ranked_rows(hits, coverage, by_record):
    for rank, hit in enumerate(hits, 1):
        rec = hit.record
        yield (
            rank, rec.qu, rec.kh, rec.index, hit.window[0].order, hit.window[-1].order,
            f"{hit.score:.12f}", f"{hit.numeric:.12f}", f"{hit.chromatic:.12f}",
            by_record[(rec.qu, rec.index)], coverage[rec.qu].complete,
        )


def write_top(path, hits, coverage, by_record, signature, sections, weight):
    lines = [
        "# Cinco candidatos y sexto puesto",
        "",
        "Ranking de similitud con la ficha observada de Huánuco. Se evaluaron "
        f"**{len(hits)} quipus** y **{sum(item.complete for item in coverage.values()):,} ventanas**.".replace(",", "."),
        f"El peso de valores es {weight:.0%} y el de color {1 - weight:.0%}. "
        "Los cortes se muestran para revisar la estructura.",
        "",
        "| Puesto | QU | KH | Ficha | Ordinales | Puntaje | Valores | Color | Ventanas de la ficha / QU |",
        "| ---: | --- | --- | ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    for rank, hit in enumerate(hits[:6], 1):
        rec = hit.record
        lines.append(
            f"| {rank} | [{rec.qu}](fichas.md#{rec.qu.lower()}) | {rec.kh} | {rec.index} | {ordinal_span(hit)} "
            f"| {hit.score:.6f} | {hit.numeric:.6f} | {hit.chromatic:.6f} "
            f"| {by_record[(rec.qu, rec.index)]} / {coverage[rec.qu].complete} |"
        )

    fifth, sixth = hits[4:6]
    values_delta = weight * (fifth.numeric - sixth.numeric)
    color_delta = (1 - weight) * (fifth.chromatic - sixth.chromatic)
    difference = fifth.score - sixth.score
    fifth_sums, sixth_sums = sums_of(fifth, sections), sums_of(sixth, sections)
    lines.extend([
        "",
        "## Quinto frente a sexto",
        "",
        f"La diferencia de **{difference:.6f}** a favor de **{fifth.record.qu} / {fifth.record.kh}** "
        f"se descompone en **{values_delta:+.6f} por valores** y **{color_delta:+.6f} por color** "
        f"frente a **{sixth.record.qu} / {sixth.record.kh}**. Las contribuciones usan los pesos de la firma.",
        "",
        "| Sección relativa | Huánuco | Quinto | Sexto |",
        "| --- | ---: | ---: | ---: |",
    ])
    for (start, stop), ref, left, right in zip(sections, signature.sums, fifth_sums, sixth_sums):
        relative = f"{start + 1}–{stop}" if stop - start > 1 else str(stop)
        lines.append(
            f"| {relative} | {ref / signature.sums.sum():.2%} "
            f"| {left / sum(fifth_sums):.2%} | {right / sum(sixth_sums):.2%} |"
        )
    lines.extend([
        "",
        f"Los cortes registrados que coinciden con Huánuco caen después de las posiciones "
        f"**{show_positions(ref_cuts_hit(fifth, signature))}** en el quinto y "
        f"**{show_positions(ref_cuts_hit(sixth, signature))}** en el sexto. "
        f"Se inspeccionaron los límites del modelo tras {show_positions(signature.cuts)}. "
        "Los cortes sirven para interpretar la comparación.",
        "",
        "[Fichas cuerda por cuerda](fichas.md) · [Ranking completo](ranking.csv) · "
        "[Validación y sensibilidad](validacion.md) · [Uso del corpus](../docs/uso-del-corpus.md)",
    ])
    write_md(path, lines)


def descendants(hit):
    children = defaultdict(list)
    for cord in hit.record.cords:
        if cord.parent:
            children[cord.parent].append(cord)
    return children


def describe_window(hit, signature, sections, pairs):
    section_at = {
        i: name for name, (start, stop) in zip(SECTION_NAMES, sections) for i in range(start, stop)
    }
    repeat_at = dict(zip(pairs, signature.repeats))
    window = hit.window
    total = sum(sums_of(hit, sections))
    children = descendants(hit)
    cuts = cuts_of(hit)
    for i, cord in enumerate(window):
        section = section_at.get(i)
        transition, model_transition = None, None
        if i in repeat_at:
            transition = "R" if cord.color == window[i + 1].color else "C"
            model_transition = "R" if repeat_at[i] else "C"
        yield {
            "position": i + 1,
            "ordinal": cord.order,
            "id": cord.id,
            "section": section,
            "share": cord.value / total if section else None,
            "transition": transition,
            "modelTransition": model_transition,
            "cut": i + 1 in cuts,
            "children": len(children[cord.id]),
        }


def write_evidence(path, local_path, hits, signature, sections, pairs):
    lines = [
        "# Fichas de evidencia",
        "",
        "Cada fila identifica una cuerda de la ventana ganadora. El aporte es la proporción "
        "del total de las 23 posiciones puntuadas. E1–E3 y L1–L3 remiten a las secciones del "
        "modelo de Huánuco. R indica repetición del código cromático y C indica cambio. "
        "La comparación se lee entre la cuerda de la fila y la siguiente.",
        "",
        "Al ejecutar el análisis, `data/analisis/evidencia_local.csv` contiene los valores, códigos "
        "de color y estados de las cuerdas citadas, junto con las subsidiarias vinculadas.",
        "",
    ]
    local_rows = []
    for rank, hit in enumerate(hits[:6], 1):
        rec = hit.record
        window = hit.window
        sums = sums_of(hit, sections)
        total = sum(sums)
        children = descendants(hit)
        equal_values = [i + 1 for i in pairs if window[i].value == window[i + 1].value]
        evaluable_branches = [
            cord for cord in window if cord.usable_value and len(children[cord.id]) >= 2
            and all(child.usable_value for child in children[cord.id])
        ]
        matching_branches = [
            cord for cord in evaluable_branches if cord.value == sum(child.value for child in children[cord.id])
        ]
        relations = [
            f"`{cord.id}` = " + " + ".join(f"`{child.id}`" for child in children[cord.id])
            for cord in matching_branches
        ]
        branch_summary = (
            f"{len(matching_branches)} de {len(evaluable_branches)} ramas evaluables presentan "
            "una suma exacta de dos o más hijas directas."
        )
        if relations:
            branch_summary += " " + ". ".join(relations) + "."
        cuts = cuts_of(hit)
        spacings = group_spacings(hit)
        upward = [cord.order for cord in window if cord.orientation == "T"]
        state = sum(sums[i] for i in STATE)
        local = sum(sums[i] for i in LOCAL)
        lines.extend([
            f"## {rec.qu}",
            "",
            f"Puesto **{rank}**, ficha **{rec.kh}**, índice {rec.index}, ordinales {ordinal_span(hit)}. "
            f"Puntaje {hit.score:.6f}, valores {hit.numeric:.6f}, color {hit.chromatic:.6f}.",
            "",
            f"- Las seis secciones E1, E2, L1, L2, E3 y L3 suman {', '.join(map(str, sums))}, respectivamente. "
            f"Los acumulados por tramo son {state} ({state / total:.2%}) "
            f"y {local} ({local / total:.2%}).",
            f"- Cortes registrados tras posiciones relativas {show_positions(cuts)}. "
            f"Coincidencias con los cortes de Huánuco tras {show_positions(ref_cuts_hit(hit, signature))}.",
            f"- Los espaciados registrados por grupo son {', '.join(spacings) or '—'}. "
            f"Clasificación T en los ordinales {show_positions(upward)}.",
            f"- Los pares adyacentes de igual valor empiezan en las posiciones relativas "
            f"{show_positions(equal_values)}. {branch_summary} Esta revisión queda fuera del puntaje.",
            "",
            "| Posición | Ordinal | Identificador de cuerda | Sección | Aporte | Color candidato / Huánuco | Corte tras cuerda | Hijas directas |",
            "| ---: | ---: | --- | --- | ---: | --- | --- | ---: |",
        ])
        descriptions = describe_window(hit, signature, sections, pairs)
        for i, (cord, detail) in enumerate(zip(window, descriptions)):
            chromatic = "—"
            if detail["transition"]:
                chromatic = f"{detail['transition']} / {detail['modelTransition']}"
            share = detail["share"]
            lines.append(
                f"| {detail['position']} | {detail['ordinal']} | `{detail['id']}` | {detail['section'] or '—'} "
                f"| {f'{share:.2%}' if share is not None else '—'} | {chromatic} "
                f"| {'Sí' if detail['cut'] else '—'} | {detail['children']} |"
            )
            linked = [cord]
            visited = set()
            while linked:
                related = linked.pop()
                if related.id in visited:
                    continue
                visited.add(related.id)
                local_rows.append((
                    rank, rec.qu, rec.kh, rec.index, i + 1, related.order, related.id,
                    related.level, related.parent, related.value, related.value_status,
                    related.color, related.color_status, related.orientation, related.group, related.spacing,
                ))
                linked.extend(reversed(children[related.id]))
        lines.append("")
    write_md(path, lines)
    write_csv(
        local_path,
        ("puesto", "qu", "kh", "ficha", "posicion_en_ventana", "ordinal", "cord_id", "nivel", "padre",
         "valor", "estado_valor", "color", "estado_color", "clasificacion", "grupo", "espaciado_cm"),
        local_rows,
    )


def write_validation(path, rankings, scores, seed, digests, window_count):
    hits = next(iter(rankings.values()))
    observed = hits[4].score
    excess = int(np.count_nonzero(scores >= observed - TIE_TOLERANCE))
    p_value = (1 + excess) / (len(scores) + 1)
    lines = [
        "# Validación del ranking",
        "",
        "La prueba global pregunta si, preservada la cobertura de cada ficha, un orden permutado "
        "de valores y colores produce cinco quipus con puntuaciones tan altas como las observadas.",
        "",
        "| Medida | Resultado |",
        "| --- | ---: |",
        f"| Quinta puntuación observada | {observed:.9f} |",
        f"| Réplicas | {len(scores)} |",
        f"| Réplicas con quinta puntuación igual o mayor | {excess} |",
        f"| **Valor p global (cola superior)** | **{p_value:.6g}** |",
        f"| Mediana nula | {np.median(scores):.9f} |",
        f"| Percentil 95 nulo | {np.quantile(scores, .95):.9f} |",
        f"| Percentil 99 nulo | {np.quantile(scores, .99):.9f} |",
        f"| Máximo nulo | {scores.max():.9f} |",
        "",
        f"Se usó la semilla `{seed}` y el generador PCG64 de NumPy {np.__version__}. "
        "En cada ficha se movieron juntas las parejas valor–color dentro de cada estrato, "
        "definido por los estados originales y la disponibilidad de valor y color. "
        "Las posiciones, los cortes físicos y las máscaras de disponibilidad quedaron fijos. "
        "Cada réplica volvió a puntuar todas las ventanas y a tomar el máximo por QU. "
        "Se usó (1 + excedencias) / (1 + réplicas), contando como empate diferencias "
        f"de hasta `{TIE_TOLERANCE:g}` por precisión numérica.",
        "",
        "El valor p corresponde a la quinta puntuación global. Los puntajes individuales "
        "se usan como medidas descriptivas de similitud con la firma.",
        "",
        "## Sensibilidad al peso de valores y color",
        "",
        "| Valores / color | Primeros cinco en orden | Sexto | Coinciden con el top 5 principal | Jaccard |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    main = {hit.record.qu for hit in hits[:5]}
    for weight, ranking in rankings.items():
        current = [hit.record.qu for hit in ranking[:5]]
        shared = len(main.intersection(current))
        jaccard = shared / len(main.union(current))
        lines.append(
            f"| {weight:.0%} / {1 - weight:.0%} | {', '.join(current)} | "
            f"{ranking[5].record.qu} | {shared}/5 | {jaccard:.3f} |"
        )
    lines.extend([
        "",
        f"Los pesos alternativos conservan las {window_count} ventanas evaluables de la comparación principal, "
        "incluido el requisito de cobertura cromática.",
        "",
        "## Controles de implementación y fuentes",
        "",
        "- KH0002 devuelve 14, 16 y 1 cuerdas de los niveles 1, 2 y 3.",
        "- La segunda colgante de QU0291/KH0304 conserva su valor ausente.",
        "- La ventana de Huánuco y su versión con los valores multiplicados por dos puntúan 1 "
        "en valores y color. Retirar un valor puntuable vuelve inelegible la ventana.",
        "",
        "| Archivo en `data/` | SHA-256 |",
        "| --- | --- |",
        *[f"| `{name}` | `{digest}` |" for name, digest in digests.items()],
        "",
        "[Quinta puntuación de cada réplica](permutaciones.csv) · [Candidatos](top5.md)",
    ])
    write_md(path, lines)
    return p_value, excess



def write_demo_data(path, weight, hits, coverage, by_record, signature, sections, pairs, scores, corpus_sha):
    reference_total = signature.sums.sum()
    candidates = []
    for rank, hit in enumerate(hits[:6], 1):
        record = hit.record
        totals = sums_of(hit, sections)
        total = sum(totals)
        candidates.append({
            "rank": rank,
            "qu": record.qu,
            "kh": record.kh,
            "score": float(hit.score),
            "numeric": float(hit.numeric),
            "chromatic": float(hit.chromatic),
            "windows": by_record[(record.qu, record.index)],
            "modelCuts": ref_cuts_hit(hit, signature),
            "shares": [amount / total for amount in totals],
            "cords": list(describe_window(hit, signature, sections, pairs)),
        })
    payload = {
        "weight": weight,
        "corpusSha256": corpus_sha,
        "evaluated": len(hits),
        "windows": sum(item.complete for item in coverage.values()),
        "sections": [
            {"name": name, "start": start + 1, "end": stop, "reference": float(amount / reference_total)}
            for name, (start, stop), amount in zip(SECTION_NAMES, sections, signature.sums)
        ],
        "candidates": candidates,
        "null": {"tolerance": TIE_TOLERANCE, "scores": scores.tolist()},
    }
    content = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    path.write_text(f"window.huarangaData = {content};\n", encoding="utf-8", newline="\n")


def write_report(output, local_path, rankings, coverage, by_record,
                 signature, sections, pairs, scores, seed, digests):
    output.mkdir(parents=True, exist_ok=True)
    weight, hits = next(iter(rankings.items()))
    write_csv(
        output / "ranking.csv",
        ("puesto", "qu", "kh", "ficha", "ordinal_inicio", "ordinal_fin", "puntaje",
         "valores", "color", "ventanas_ficha", "ventanas_qu"),
        ranked_rows(hits, coverage, by_record),
    )
    write_csv(
        output / "cobertura.csv",
        ("qu", "resultado", "fichas_con_cuerdas", "max_colgantes_en_ficha",
         "ventanas_consecutivas", "ventanas_con_valores", "ventanas_evaluables"),
        ((qu, item.outcome, item.records, item.max_pendants, item.consecutive, item.values, item.complete)
         for qu, item in coverage.items()),
    )
    write_csv(output / "permutaciones.csv", ("replica", "quinta_puntuacion"),
              ((i, f"{score:.12f}") for i, score in enumerate(scores, 1)))
    write_top(output / "top5.md", hits, coverage, by_record, signature, sections, weight)
    write_evidence(output / "fichas.md", local_path, hits, signature, sections, pairs)
    window_count = format(sum(item.complete for item in coverage.values()), ",").replace(",", ".")
    p_value, excess = write_validation(output / "validacion.md", rankings, scores, seed, digests, window_count)
    write_demo_data(
        output / "demo-data.js", weight, hits, coverage, by_record, signature, sections, pairs, scores,
        digests["quipus.sqlite"],
    )
    print(f"Valor p global {p_value:.4f} ({excess}/{len(scores)} réplicas alcanzaron el umbral).")
    print("Cobertura:", dict(Counter(item.outcome for item in coverage.values())))
