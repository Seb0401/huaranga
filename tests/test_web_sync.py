"""La copia del motor que usa la web (web/api/py) debe ser idéntica a src/huaranga/motor."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FILES = ["align.py", "load.py", "nulls.py", "protocol.py", "sums.py"]


@pytest.mark.parametrize("name", FILES)
def test_web_motor_copy_is_identical(name):
    src = ROOT / "src" / "huaranga" / "motor" / name
    web = ROOT / "web" / "api" / "py" / "huaranga" / "motor" / name
    assert web.read_bytes() == src.read_bytes(), f"Ejecuta: python web/scripts/sync.py ({name})"
