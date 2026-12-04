"""Tests for the benchmark evaluation report."""

from parkinsons_Motor.evaluation import eval_suite


def test_provenance_records_commit_version_and_date() -> None:
    meta = eval_suite.provenance()
    assert set(meta) == {"git_commit", "git_dirty", "package_version", "generated_on"}
    assert meta["git_commit"] is None or len(meta["git_commit"]) == 40
    assert len(meta["generated_on"]) == 10  # YYYY-MM-DD


def test_markdown_report_states_its_provenance() -> None:
    meta = {
        "git_commit": "a" * 40,
        "git_dirty": False,
        "package_version": "0.1.0",
        "generated_on": "2026-12-03",
    }
    public = {task: {} for task in eval_suite.TASKS}
    extended = {task: {} for task in eval_suite.EXTENDED_TASKS}
    heldout = {task: {} for task in eval_suite.TASKS + eval_suite.EXTENDED_TASKS}
    report = eval_suite.build_markdown(public, extended, heldout, meta)
    assert f"from commit `{'a' * 40}`" in report
    assert "package version 0.1.0" in report
