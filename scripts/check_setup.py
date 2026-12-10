"""Check a local setup without changing it: Python version, packages and calibration data.

Read-only and offline: it installs, downloads and repairs nothing, and prints no tokens or
environment variables. Each package is imported, so a broken install fails as well as a
missing one; importing parkinsons_Motor has no side effects (it reads no .env and needs no
token). Each failed check prints the command that fixes it. Exits with 1 if a required check
fails.

Usage (from the repository root):
    make doctor                     # uses parkinsons_Motor/.venv; never creates it
    uv run --no-sync --project parkinsons_Motor python scripts/check_setup.py
    python scripts/check_setup.py   # any Python, even when uv or the environment is broken
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

MIN_PYTHON = (3, 11)  # keep in step with requires-python in parkinsons_Motor/pyproject.toml
# Required modules and the dependency in parkinsons_Motor/pyproject.toml that provides each.
REQUIRED = {
    "openenv": "openenv-core",
    "numpy": "numpy",
    "scipy": "scipy",
    "openai": "openai",
    "parkinsons_Motor": "openenv-parkinsons_Motor",
}
# Optional modules and the extra that installs each.
OPTIONAL = {"matplotlib": "analysis", "pandas": "analysis", "gymnasium": "rl"}
CALIBRATION_DIR = (
    Path(__file__).resolve().parents[1] / "parkinsons_Motor" / "fleming-model-based-brain"
) / "Model_Results"
LFS_POINTER_PREFIX = b"version https://git-lfs.github.com/spec/"
SYNC = "cd parkinsons_Motor; uv sync --extra dev"  # the install command in CONTRIBUTING.md


def import_problem(module: str) -> str:
    """Why ``module`` cannot be imported, or "" if it imports."""
    try:
        importlib.import_module(module)
    except ModuleNotFoundError as exc:
        if exc.name == module:
            return "is not installed"
        return f"fails to import: {exc}"  # a dependency of the module is missing
    except Exception as exc:
        return f"fails to import: {type(exc).__name__}: {exc}"
    return ""


def lfs_pointers(directory: Path) -> list[Path]:
    """The CSVs in ``directory`` that are Git LFS pointer files instead of data."""
    pointers = []
    for path in sorted(directory.glob("*.csv")):
        with open(path, "rb") as handle:
            if handle.read(len(LFS_POINTER_PREFIX)) == LFS_POINTER_PREFIX:
                pointers.append(path)
    return pointers


def report(status: str, message: str, fix: str = "") -> None:
    print(f"  [{status}] {message}")
    if fix:
        print(f"         fix: {fix}")


def check_required() -> bool:
    ok = True
    version = ".".join(map(str, sys.version_info[:3]))
    if sys.version_info[:2] >= MIN_PYTHON:
        report("ok", f"Python {version}")
    else:
        ok = False
        needed = ".".join(map(str, MIN_PYTHON))
        report("FAIL", f"Python {version}, but {needed} or newer is needed", SYNC)

    for module, dependency in REQUIRED.items():
        problem = import_problem(module)
        if not problem:
            report("ok", module)
        else:
            ok = False
            report("FAIL", f"{module} {problem} ({dependency})", SYNC)

    lfs_fix = "git lfs install; git lfs pull"
    csvs = sorted(CALIBRATION_DIR.glob("*.csv"))
    pointers = lfs_pointers(CALIBRATION_DIR)
    if not csvs:
        ok = False
        report("FAIL", f"no calibration data in {CALIBRATION_DIR}", lfs_fix)
    elif pointers:
        ok = False
        names = ", ".join(path.name for path in pointers[:3])
        more = f" and {len(pointers) - 3} more" if len(pointers) > 3 else ""
        report(
            "FAIL",
            f"{len(pointers)} calibration files are Git LFS pointers: {names}{more}",
            lfs_fix,
        )
    else:
        report("ok", f"calibration data ({len(csvs)} files)")
    return ok


def check_optional() -> None:
    for module, extra in OPTIONAL.items():
        problem = import_problem(module)
        if not problem:
            report("ok", f"{module} ({extra} extra)")
        else:
            # --inexact keeps the extras already installed; a plain `uv sync --extra` removes them.
            fix = f"cd parkinsons_Motor; uv sync --inexact --extra {extra}"
            report("--", f"{module} {problem} ({extra} extra)", fix)


def main() -> int:
    print(f"Checking {sys.executable}")
    print("Required:")
    ok = check_required()
    print("Optional:")
    check_optional()
    print("Setup looks good." if ok else "Setup is incomplete: run the fix commands above.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
