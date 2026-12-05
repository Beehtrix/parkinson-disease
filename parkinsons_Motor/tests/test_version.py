"""The package exposes its version, matching pyproject.toml."""

import re
from pathlib import Path

import parkinsons_Motor

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def test_version_matches_pyproject() -> None:
    # Parsed with a regex rather than tomllib, which only exists from Python 3.11.
    declared = re.search(r'^version = "([^"]+)"', PYPROJECT.read_text(), re.M).group(1)
    assert parkinsons_Motor.__version__ == declared
