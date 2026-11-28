"""Ejecuta la firma de Huánuco y el contraste por permutación de Huaranga."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import dataclass, replace
from itertools import groupby
from pathlib import Path

import numpy as np

from informe_ranking import write_report
from verificar_corpus import DATA, connect, verify_medium, verify_model


ROOT = Path(__file__).resolve().parents[1]
WIDTH = 26
SECTIONS = ((0, 2), (2, 6), (6, 12), (12, 21), (24, 25), (25, 26))
USED = tuple(position for start, stop in SECTIONS for position in range(start, stop))
PAIRS = np.array([*range(20), 24])
WEIGHTS = (0.8, 1.0, 0.6)
CORPUS = "quipus.sqlite"
MODEL = "huanuco/quipus.sqlite"


@dataclass(frozen=True)
class Cord:
    id: str
    order: int | None
    value: int | float | None
    color: str | None
    value_status: str
    color_status: str
    level: int
    parent: str | None
    orientation: str | None
    group: int | None
    spacing: float | None

    @property
    def usable_value(self):
        return (
            self.value_status == "available"
            and isinstance(self.value, (int, float))
            and self.value > 0
        )

    @property
    def usable_color(self):
        return self.color_status == "complete" and bool(self.color and self.color.strip())


@dataclass(frozen=True)
class Record:
    qu: str
    index: int
    kh: str | None
    cords: tuple[Cord, ...]
    pendants: tuple[Cord, ...]


@dataclass(frozen=True)
class Signature:
    sums: np.ndarray
    repeats: np.ndarray
    cuts: tuple[int, ...]


@dataclass(frozen=True)
class Hit:
    record: Record
    offset: int
    score: float
    numeric: float
    chromatic: float

    @property
    def window(self):
        return self.record.pendants[self.offset:self.offset + WIDTH]


@dataclass
class Coverage:
    records: int = 0
    max_pendants: int = 0
    consecutive: int = 0
    values: int = 0
    complete: int = 0

    @property
    def outcome(self):
        if self.complete:
            return "evaluable"
        if self.values:
            return "faltan_colores_completos"
        if self.consecutive:
            return "faltan_valores_disponibles"
        if self.max_pendants >= WIDTH:
            return "ordinales_discontinuos_o_repetidos"
        if self.max_pendants:
            return "menos_de_26_colgantes"
        if self.records:
            return "sin_colgantes_de_nivel_1"
        return "sin_cuerdas"


def read_records(path):
    with closing(connect(path)) as db:
        inventory = {
            qu: json.loads(kh) for qu, kh in db.execute(
                "SELECT quipu_id, okr_ids FROM quipu ORDER BY quipu_id"
            )
        }
        rows = db.execute(
            """
            SELECT quipu_id, record_index, cord_id, recorded_order, total_value,
                   color_pattern, value_status, color_status, okr_level, parent_cord_id,
                   okr_classification, okr_group_id, group_spacing_cm
            FROM cord
            ORDER BY quipu_id, record_index, okr_level, recorded_order, cord_id
            """
        )
        records = []
        for (qu, index), entries in groupby(rows, key=lambda row: row[:2]):
            ids = inventory[qu]
            kh = ids[index - 1] if index <= len(ids) else None
            cords = tuple(Cord(*row[2:]) for row in entries)
            records.append(Record(qu, index, kh, cords, tuple(c for c in cords if c.level == 1)))
    return inventory, records


def eligible_starts(pendants, coverage):
    """Cuenta los filtros acumulados y devuelve los inicios que pasan todos."""
    coverage.records += 1
    coverage.max_pendants = max(coverage.max_pendants, len(pendants))
    orders = Counter(cord.order for cord in pendants)
    valid_order = [cord.order is not None and orders[cord.order] == 1 for cord in pendants]
    valid_value = [cord.usable_value for cord in pendants]
    valid_color = [cord.usable_color for cord in pendants]
    starts = []
    for offset in range(len(pendants) - WIDTH + 1):
        end = offset + WIDTH - 1
        if not all(valid_order[offset:end + 1]):
            continue
        if pendants[end].order - pendants[offset].order != WIDTH - 1:
            continue
        coverage.consecutive += 1
        if not all(valid_value[offset + i] for i in USED):
            continue
        coverage.values += 1
        if all(valid_color[offset + i] for i in USED):
            coverage.complete += 1
            starts.append(offset)
    return starts


def arrays(pendants):
    values = np.array([cord.value if cord.usable_value else 0 for cord in pendants], dtype=float)
    codes = {}
    colors = np.array([codes.setdefault(cord.color, len(codes)) for cord in pendants])
    return values, colors


def section_sums(values):
    return np.column_stack([values[:, start:stop].sum(axis=1) for start, stop in SECTIONS])


def repeat_pairs(colors):
    return colors[:, PAIRS] == colors[:, PAIRS + 1]


def score(values, colors, signature):
    sums = section_sums(values)
    observed_total = sums.sum(axis=1)
    reference_total = signature.sums.sum()
    # Multiplicar antes de dividir reduce diferencias de redondeo entre formas proporcionales.
    distance = np.abs(sums * reference_total - signature.sums * observed_total[:, None])
    numeric = 1 - distance.sum(axis=1) / (2 * reference_total * observed_total)
    repeats = repeat_pairs(colors)
    matched_repeats = (repeats & signature.repeats).sum(axis=1)
    matched_changes = (~repeats & ~signature.repeats).sum(axis=1)
    chromatic = 0.5 * (
        matched_repeats / signature.repeats.sum() + matched_changes / (~signature.repeats).sum()
    )
    return numeric, chromatic


def reference():
    _, records = read_records(MODEL)
    record, = records
    if record.qu != "QU1001" or len(record.pendants) != WIDTH:
        raise ValueError("La firma requiere la ficha QU1001 con 26 colgantes.")
    with closing(connect(MODEL)) as db:
        cuts = tuple(
            end for (end,) in db.execute(
                "SELECT last_order FROM model_group_spacing WHERE last_order < ? ORDER BY last_order",
                (WIDTH,),
            )
        )
    values, colors = arrays(record.pendants)
    signature = Signature(section_sums(values[None, :])[0], repeat_pairs(colors[None, :])[0], cuts)
    if tuple(signature.sums) != (800, 700, 800, 580, 500, 500) or signature.repeats.sum() != 11:
        raise ValueError("La ficha de referencia difiere de la firma verificada.")
    return record, signature


def verify_signature(record, signature):
    values, colors = arrays(record.pendants)
    original = score(values[None, :], colors[None, :], signature)
    scaled = score((values * 2)[None, :], colors[None, :], signature)
    missing = (replace(record.pendants[0], value=None, value_status="no_knots"), *record.pendants[1:])
    missing_passed = eligible_starts(missing, Coverage())
    if any(value.item() != 1.0 for value in (*original, *scaled)) or missing_passed:
        raise ValueError("Falló el control de referencia, escala o dato ausente.")
    print("OK  Controles de firma: original, escala ×2 y exclusión por valor ausente.")


def strata(pendants, base_index):
    grouped = defaultdict(list)
    for i, cord in enumerate(pendants, base_index):
        key = (cord.value_status, cord.color_status, cord.usable_value, cord.usable_color)
        grouped[key].append(i)
    return [np.array(indices) for indices in grouped.values() if len(indices) > 1]


def prepare(inventory, records):
    coverage = {qu: Coverage() for qu in inventory}
    eligible_by_record = {}
    pendants, windows, memberships, shuffles = [], [], [], []
    for record in records:
        starts = eligible_starts(record.pendants, coverage[record.qu])
        if starts:
            eligible_by_record[(record.qu, record.index)] = len(starts)
            base_index = len(pendants)
            shuffles.extend(strata(record.pendants, base_index))
            pendants.extend(record.pendants)
            windows.extend(base_index + start for start in starts)
            memberships.extend((record, start) for start in starts)
    if sum(item.complete > 0 for item in coverage.values()) < 6:
        raise ValueError("Se requieren seis quipus para comparar el quinto y el sexto puesto.")
    values, colors = arrays(pendants)
    window_indices = np.array(windows)[:, None] + np.arange(WIDTH)
    _, qu_indices = np.unique([record.qu for record, _ in memberships], return_inverse=True)
    return coverage, eligible_by_record, memberships, values, colors, window_indices, qu_indices, shuffles


def order_hits(numeric, chromatic, memberships, weight):
    combined = weight * numeric + (1 - weight) * chromatic
    sorted_indices = sorted(
        range(len(combined)),
        key=lambda i: (-combined[i], memberships[i][0].qu, memberships[i][0].index, memberships[i][1]),
    )
    winners = {}
    for i in sorted_indices:
        record, offset = memberships[i]
        if record.qu not in winners:
            winners[record.qu] = Hit(record, offset, combined[i], numeric[i], chromatic[i])
    return list(winners.values())


def permute_scores(values, colors, windows, qu_indices, shuffles, signature, replicas, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    base = np.arange(len(values))
    fifth_scores = np.empty(replicas)
    weight = WEIGHTS[0]
    group_count = int(qu_indices.max()) + 1
    for i in range(replicas):
        indices = base.copy()
        for slots in shuffles:
            indices[slots] = rng.permutation(slots)
        permuted_windows = indices[windows]
        numeric, chromatic = score(values[permuted_windows], colors[permuted_windows], signature)
        strongest = np.full(group_count, -np.inf)
        np.maximum.at(strongest, qu_indices, weight * numeric + (1 - weight) * chromatic)
        fifth_scores[i] = np.partition(strongest, -5)[-5]
    return fifth_scores


def digests():
    hashes = {}
    for name in (CORPUS, MODEL):
        with (DATA / name).open("rb") as stream:
            hashes[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replicas", type=int, default=999)
    parser.add_argument("--semilla", type=int, default=1549)
    parser.add_argument("--salida", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    if args.replicas < 1 or args.semilla < 0:
        parser.error("--replicas debe ser positivo y --semilla debe ser no negativa")
    verify_medium()
    verify_model()
    reference_record, signature = reference()
    verify_signature(reference_record, signature)
    inventory, records = read_records(CORPUS)
    coverage, by_record, members, values, colors, windows, qu_indices, shuffles = prepare(inventory, records)
    numeric, chromatic = score(values[windows], colors[windows], signature)
    rankings = {weight: order_hits(numeric, chromatic, members, weight) for weight in WEIGHTS}
    print(f"Evaluados {len(rankings[WEIGHTS[0]])} quipus y {len(windows)} ventanas.", flush=True)
    fifth_scores = permute_scores(values, colors, windows, qu_indices, shuffles, signature, args.replicas, args.semilla)
    write_report(
        args.salida, DATA / "analisis" / "evidencia_local.csv", rankings, coverage, by_record,
        signature, SECTIONS, PAIRS, fifth_scores, args.semilla, digests(),
    )
    print(f"Resultados escritos en {args.salida.resolve()}")


if __name__ == "__main__":
    main()
