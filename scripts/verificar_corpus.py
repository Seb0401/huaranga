"""Comprueba la integridad de Medium y dos ejemplos de la guía oficial."""

import sqlite3
from contextlib import closing
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / "data"


def connect(relative_path):
    path = DATA / relative_path
    if not path.is_file():
        raise FileNotFoundError(f"Falta {path}. Ejecuta scripts/descargar_datos.py primero.")
    return sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)


def check(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: se esperaba {expected}, se obtuvo {actual}")
    print(f"OK  {label}: {actual}")


def verify_medium():
    with closing(connect("quipus.sqlite")) as db:
        check("Integridad de Medium", db.execute("PRAGMA quick_check").fetchone(), ("ok",))
        check("Entradas del inventario", db.execute("SELECT COUNT(*) FROM quipu").fetchone()[0], 600)
        check(
            "Cuerdas y entradas QU con cuerdas",
            db.execute("SELECT COUNT(*), COUNT(DISTINCT quipu_id) FROM cord").fetchone(),
            (52706, 583),
        )
        check(
            "Fichas con cuerdas",
            db.execute("SELECT COUNT(*) FROM (SELECT DISTINCT quipu_id, record_index FROM cord)").fetchone()[0],
            588,
        )
        for quipu, kh, query, expected in (
            ("QU0001", "KH0002", "SELECT okr_level, COUNT(*) FROM ficha GROUP BY okr_level ORDER BY okr_level",
             [(1, 14), (2, 16), (3, 1)]),
            ("QU0291", "KH0304",
             "SELECT total_value FROM ficha WHERE okr_level = 1 ORDER BY recorded_order, cord_id LIMIT 2",
             [(1,), (None,)]),
        ):
            rows = db.execute(
                """
                WITH ficha AS (
                    SELECT c.*
                    FROM quipu AS q
                    JOIN json_each(q.okr_ids) AS kh
                    JOIN cord AS c ON c.quipu_id = q.quipu_id AND c.record_index = CAST(kh.key AS INTEGER) + 1
                    WHERE q.quipu_id = ? AND kh.value = ?
                )
                """ + query,
                (quipu, kh),
            ).fetchall()
            check(f"{quipu} / {kh}", rows, expected)


def verify_model():
    with closing(connect("huanuco/quipus.sqlite")) as db:
        check("Integridad de Huánuco", db.execute("PRAGMA quick_check").fetchone(), ("ok",))
        check("Identificador de Huánuco", db.execute("SELECT quipu_id FROM quipu").fetchall(), [("QU1001",)])
        check(
            "Cuerdas por nivel de Huánuco",
            db.execute("SELECT okr_level, COUNT(*) FROM cord GROUP BY okr_level ORDER BY okr_level").fetchall(),
            [(1, 26), (2, 2)],
        )
        subtotals = db.execute(
            """
            SELECT SUM(CASE WHEN recorded_order BETWEEN 1 AND 6 OR recorded_order = 25 THEN total_value END),
                   SUM(CASE WHEN recorded_order BETWEEN 7 AND 21 OR recorded_order = 26 THEN total_value END)
            FROM cord
            WHERE okr_level = 1
            """
        ).fetchone()
        check("Subtotales estatal y local de la ficha", subtotals, (2000, 1880))


def main():
    try:
        verify_medium()
        verify_model()
    except (OSError, sqlite3.Error, ValueError) as error:
        print(f"ERROR  {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
