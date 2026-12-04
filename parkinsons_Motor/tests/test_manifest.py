"""openenv.yaml is maintained by hand; keep its task descriptions in sync with the registry."""

import re
from pathlib import Path

import pytest
import yaml

from parkinsons_Motor.tasks.registry import TASK_REGISTRY

MANIFEST = yaml.safe_load((Path(__file__).resolve().parents[1] / "openenv.yaml").read_text())
TASKS = MANIFEST["tasks"]


def test_manifest_points_at_the_server_app() -> None:
    assert MANIFEST["app"] == "server.app:app"
    assert MANIFEST["port"] == 8000


@pytest.mark.parametrize("entry", TASKS, ids=[t["id"] for t in TASKS])
def test_difficulty_matches_registry(entry: dict) -> None:
    assert entry["difficulty"] == TASK_REGISTRY[entry["id"]].difficulty


@pytest.mark.parametrize("entry", TASKS, ids=[t["id"] for t in TASKS])
def test_stated_episode_length_matches_registry(entry: dict) -> None:
    match = re.search(r"\((\d+) steps\)|over (\d+) steps", entry["description"])
    assert match, f"{entry['id']}: description should state the episode length"
    stated = int(match.group(1) or match.group(2))
    assert stated == TASK_REGISTRY[entry["id"]].n_steps


@pytest.mark.parametrize("entry", TASKS, ids=[t["id"] for t in TASKS])
def test_stated_safety_budget_matches_registry(entry: dict) -> None:
    match = re.search(r"budget \(([0-9.]+)\)", entry["description"])
    if match:
        assert float(match.group(1)) == TASK_REGISTRY[entry["id"]].max_side_effect_load
