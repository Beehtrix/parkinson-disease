"""Offline unit tests for scripts/fetch_stats.py formatting."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "fetch_stats.py"
SPEC = importlib.util.spec_from_file_location("fetch_stats", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
fetch_stats = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fetch_stats)

SAMPLE_STATS = {
    "fetched_at_utc": "2026-12-12 09:00 UTC",
    "pypi": {
        "package": "openenv-parkinsons-motor",
        "version": "0.2.1",
        "last_day": 12,
        "last_week": 84,
        "last_month": 320,
        "total_no_mirrors": 320,
        "status": "ok",
    },
    "hf_space": {
        "id": "virustechhacks/parkinsons_Motor",
        "likes": 5,
        "stage": "RUNNING",
        "status": "ok",
    },
    "hf_model": {
        "id": "virustechhacks/dbs-grpo-qwen3-4b",
        "downloads": 42,
        "likes": 3,
        "status": "ok",
    },
    "github": {
        "repo": "VirusHacks/parkinson-disease",
        "stars": 10,
        "forks": 13,
        "open_issues": 81,
        "views_14d": 250,
        "unique_visitors_14d": 90,
        "clones_14d": 40,
        "unique_cloners_14d": 15,
        "status": "ok",
    },
}


def test_render_markdown_includes_all_sections() -> None:
    md = fetch_stats.render_markdown(SAMPLE_STATS)
    assert "openenv-parkinsons-motor" in md
    assert "`0.2.1`" in md
    assert "RUNNING" in md
    assert "250 views (90 unique)" in md


def test_render_text_handles_missing_values() -> None:
    sparse = {
        **SAMPLE_STATS,
        "pypi": {**SAMPLE_STATS["pypi"], "last_day": None, "version": None},
        "github": {**SAMPLE_STATS["github"], "views_14d": None, "clones_14d": None},
    }
    text = fetch_stats.render_text(sparse)
    assert "day: —" in text
    assert "14d views" not in text
