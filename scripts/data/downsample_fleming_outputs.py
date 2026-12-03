"""Downsample raw Fleming et al. (2023) motor-network outputs for the environment.

Provenance: the force and sEMG traces shipped in
``parkinsons_Motor/fleming-model-based-brain/Model_Results/`` were produced by
running the Fleming motor network model and then keeping every 100th row of
four high-rate CSVs (``Force_amplitude_values``, ``Force_times``,
``sEMG_values``, ``sEMG_times``). All other CSVs are used at their original
rate. This script reproduces that step.

It never modifies its input: downsampled copies are written to ``--output``,
so running it twice cannot thin the data a second time.

Usage::

    python scripts/data/downsample_fleming_outputs.py RAW_MODEL_RESULTS_DIR \
        --output parkinsons_Motor/fleming-model-based-brain/Model_Results
"""

from __future__ import annotations

import argparse
from pathlib import Path

HIGH_RATE_FILES = (
    "Force_amplitude_values.csv",
    "Force_times.csv",
    "sEMG_values.csv",
    "sEMG_times.csv",
)
DEFAULT_FACTOR = 100


def downsample(src: Path, dst: Path, factor: int = DEFAULT_FACTOR) -> tuple[int, int]:
    """Write every ``factor``-th line of ``src`` (starting at the first) to ``dst``.

    Returns the number of input and output lines.
    """
    lines = src.read_text().splitlines(keepends=True)
    kept = lines[::factor]
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("".join(kept))
    return len(lines), len(kept)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "raw_dir", type=Path, help="Model_Results directory from a raw Fleming model run"
    )
    parser.add_argument(
        "--output", type=Path, required=True, help="directory to write downsampled CSVs to"
    )
    parser.add_argument(
        "--factor", type=int, default=DEFAULT_FACTOR, help="keep every N-th row (default: 100)"
    )
    args = parser.parse_args()

    if args.raw_dir.resolve() == args.output.resolve():
        parser.error("--output must differ from raw_dir; this script never overwrites its input")

    for name in HIGH_RATE_FILES:
        src = args.raw_dir / name
        if not src.exists():
            parser.error(f"missing input file: {src}")
        n_in, n_out = downsample(src, args.output / name, args.factor)
        print(f"{name}: {n_in} -> {n_out} rows")


if __name__ == "__main__":
    main()
