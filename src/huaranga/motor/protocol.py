"""El modelo etnohistórico (Quipu de Huánuco, 1549) como "quipu consulta".

Fuente: presentación de Alejo Rojas, "Quipu Huánuco" (hackatón 2026):
- Lámina "Protocolo del quipu de Huánuco (1549)": servicios, categorías y sumas.
- Diapositiva del modelo reconstruido (versión canónica): 23 colgantes en 3 bloques.
- Diapositiva previa (versión 1549 completa): con subsidiarias y bloque local.

Valores y colores se transcriben del dibujo del modelo. Los códigos de color usan la
notación OKR/Ascher solo como etiquetas: el motor compara colores de forma *relacional*
(¿igual a la cuerda anterior?), no por su nombre.

Discrepancias abiertas (consultar a mentores):
- En la versión canónica el bloque B suma 1380, pero la lámina indica 1500.
- En la versión 1549 los cargadores de tambo figuran con 80 en el texto y 40 en el dibujo.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .load import Cord, Record


@dataclass(frozen=True)
class ModelCord:
    service: str
    category: str
    block: str
    value: int
    color: str
    subsidiaries: tuple[tuple[str, int, str], ...] = ()


@dataclass(frozen=True)
class Model:
    name: str
    title: str
    source: str
    cords: tuple[ModelCord, ...]
    block_titles: dict
    notes: tuple[str, ...] = ()

    @property
    def values(self) -> np.ndarray:
        return np.array([c.value for c in self.cords], dtype=float)

    @property
    def colors(self) -> list[str]:
        return [c.color for c in self.cords]

    @property
    def boundaries(self) -> np.ndarray:
        """True si la cuerda i abre un bloque (cambio de grupo antes de i)."""
        b = [True]
        for prev, cur in zip(self.cords, self.cords[1:]):
            b.append(cur.block != prev.block)
        return np.array(b, dtype=bool)

    def blocks(self) -> list[tuple[str, list[int], int]]:
        out: list[tuple[str, list[int], int]] = []
        for i, c in enumerate(self.cords):
            if not out or out[-1][0] != c.block:
                out.append((c.block, [], 0))
            name, idx, s = out[-1]
            idx.append(i)
            out[-1] = (name, idx, s + c.value)
        return out

    def categories(self) -> list[tuple[str, list[int], int]]:
        out: list[tuple[str, list[int], int]] = []
        for i, c in enumerate(self.cords):
            if not out or out[-1][0] != c.category:
                out.append((c.category, [], 0))
            name, idx, s = out[-1]
            idx.append(i)
            out[-1] = (name, idx, s + c.value)
        return out

    @property
    def total(self) -> int:
        return int(sum(c.value for c in self.cords))

    def to_record(
        self,
        scale: float = 1.0,
        quipu_id: str = "SYN",
        rng: np.random.Generator | None = None,
        noise: float = 0.0,
        missing: float = 0.0,
    ) -> Record:
        """Construye un registro sintético (control positivo).

        scale: factor por el que se DIVIDEN los valores (10 => versión 'pachaca').
        noise: probabilidad de alterar el valor de una cuerda (±1..3 unidades o ±10 %).
        missing: probabilidad de que una cuerda quede sin dato (no_knots).
        """
        rng = rng or np.random.default_rng(0)
        cords: list[Cord] = []
        block_ids: dict[str, int] = {}
        for i, mc in enumerate(self.cords, start=1):
            gid = block_ids.setdefault(mc.block, len(block_ids) + 1)
            v: int | None = int(round(mc.value / scale))
            status = "available"
            if noise and rng.random() < noise:
                delta = max(1, int(round(abs(v) * 0.1)))
                v = max(1, v + int(rng.choice([-1, 1])) * int(rng.integers(1, delta + 2)))
            if missing and rng.random() < missing:
                v, status = None, "no_knots"
            cid = f"{quipu_id}:{i}"
            cords.append(
                Cord(cid, 1, i, v, status, mc.color, "complete", None, None, gid, 0.0,
                     label=mc.service)
            )
            for k, (sname, sval, scol) in enumerate(mc.subsidiaries, start=1):
                cords.append(
                    Cord(f"{cid}.{k}", 2, k, int(round(sval / scale)), "available", scol,
                         "complete", cid, None, gid, 0.0, label=sname)
                )
        return Record(quipu_id, 1, f"{self.name}@1/{scale:g}", self.title, None, None, None,
                      cords, synthetic=True)


_A = "A"  # Servicio estatal I (Cuzco, yanaconas, mitmas)
_B = "B"  # Seis categorías productivas
_C = "C"  # Guerra y servicio local
_D = "D"  # Servicios locales del tambo (versión 1549)

_BLOCK_A = (
    ModelCord("Albañiles (paredes en el Cuzco)", "Cuzco 800", _A, 400, "W"),
    ModelCord("Agricultores (chácaras del Cuzco)", "Cuzco 800", _A, 400, "W:MB"),
    ModelCord("Yanaconas de Huayna Capac", "Yanaconas 300", _A, 150, "MB"),
    ModelCord("Yanaconas de Tupac Inca Yupanqui", "Yanaconas 300", _A, 150, "MB"),
    ModelCord("Mitmas a Chachapoyas", "Mitmas 400", _A, 200, "W"),
    ModelCord("Mitmas a Quito", "Mitmas 400", _A, 200, "W"),
)
_BLOCK_B = (
    ModelCord("Mineros de oro", "1 Extractores 360", _B, 120, "W"),
    ModelCord("Mineros de plata", "1 Extractores 360", _B, 60, "W"),
    ModelCord("Recolectores de plumas", "1 Extractores 360", _B, 120, "W"),
    ModelCord("Recolectores de miel", "1 Extractores 360", _B, 60, "W"),
    ModelCord("Tejedores (cumbicos)", "2 Tejedores 440", _B, 400, "LB"),
    ModelCord("Tintoreros", "2 Tejedores 440", _B, 40, "LB"),
    ModelCord("Guardas de ganado", "3 Pastores 240", _B, 240, "W"),
    ModelCord("Guardas de maíz", "4 Productores 180", _B, 40, "LB"),
    ModelCord("Guardas de ají", "4 Productores 180", _B, 40, "LB"),
    ModelCord("Guardas de sal", "4 Productores 180", _B, 40, "LB"),
    ModelCord("Guardas de coca", "4 Productores 180", _B, 60, "LB"),
    ModelCord("Cazadores de venados", "5 Cazadores 40", _B, 40, "W"),
    ModelCord("Zapateros", "6 Artesanos 120", _B, 40, "LB"),
    ModelCord("Carpinteros", "6 Artesanos 120", _B, 40, "LB"),
    ModelCord("Alfareros", "6 Artesanos 120", _B, 40, "LB"),
)
_BLOCK_C = (
    ModelCord("Soldados y hamaqueros", "Estatal guerra 500", _C, 500, "W"),
    ModelCord("Agricultores y otros servicios (local)", "Local 500", _C, 500, "W:MB"),
)

HUANUCO_CANONICO = Model(
    name="huanuco_canonico",
    title="Quipu de Huánuco — modelo canónico (4 huarangas)",
    source="Presentación A. Rojas, diapositiva del modelo reconstruido",
    cords=_BLOCK_A + _BLOCK_B + _BLOCK_C,
    block_titles={_A: "Estatal I (1500)", _B: "Categorías productivas", _C: "Guerra y local (1000)"},
    notes=(
        "Bloque B suma 1380 en el dibujo; la lámina indica 1500 (discrepancia abierta).",
        "Total dibujado 3880; total declarado 4000 = 4 huarangas.",
    ),
)

_BLOCK_A_1549 = (
    _BLOCK_A[0],
    _BLOCK_A[1],
    ModelCord("Yanaconas de Huayna Capac", "Yanaconas 300", _A, 150, "MB",
              (("Yanaconas adicionales", 10, "B"),)),
    ModelCord("Yanaconas de Tupac Inca Yupanqui", "Yanaconas 300", _A, 150, "MB",
              (("Yanaconas adicionales", 20, "B"),)),
    _BLOCK_A[4],
    _BLOCK_A[5],
)
_BLOCK_D = (
    ModelCord("Guardas de tambo", "Local tambo", _D, 68, "B"),
    ModelCord("Cargadores de tambo", "Local tambo", _D, 40, "G"),
    ModelCord("Guardas de las vírgenes del Inca", "Local tambo", _D, 40, "G"),
)

HUANUCO_1549 = Model(
    name="huanuco_1549",
    title="Quipu de Huánuco — versión 1549 con subsidiarias y servicio de tambo",
    source="Presentación A. Rojas, diapositiva previa al modelo canónico",
    cords=_BLOCK_A_1549 + _BLOCK_B + _BLOCK_D + _BLOCK_C,
    block_titles={_A: "Estatal I", _B: "Categorías productivas", _D: "Tambo (local)",
                  _C: "Guerra y local"},
    notes=("Cargadores de tambo: 80 en el texto de la visita, 40 en el dibujo.",),
)

MODELS = {m.name: m for m in (HUANUCO_CANONICO, HUANUCO_1549)}


def get_model(name: str = "huanuco_canonico") -> Model:
    try:
        return MODELS[name]
    except KeyError:
        raise KeyError(f"Modelo desconocido: {name}. Opciones: {', '.join(MODELS)}") from None
