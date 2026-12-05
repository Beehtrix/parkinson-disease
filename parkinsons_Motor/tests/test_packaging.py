"""The installed package contains every subpackage and the data the environment needs."""

from pathlib import Path

import pytest

tomllib = pytest.importorskip("tomllib")  # Python 3.11+

PKG = Path(__file__).resolve().parents[1]
CONFIG = tomllib.loads((PKG / "pyproject.toml").read_text())["tool"]["setuptools"]


def test_every_subpackage_is_packaged():
    on_disk = {
        "parkinsons_Motor." + p.parent.name
        for p in PKG.glob("*/__init__.py")
        if not p.parent.name.startswith(".")
    }
    assert on_disk <= set(CONFIG["packages"])


def test_calibration_data_is_packaged():
    patterns = CONFIG["package-data"]["parkinsons_Motor"]
    results = sorted((PKG / "fleming-model-based-brain" / "Model_Results").glob("*.csv"))
    assert results
    for path in results:
        rel = path.relative_to(PKG)
        assert any(rel.match(pattern) for pattern in patterns), rel
