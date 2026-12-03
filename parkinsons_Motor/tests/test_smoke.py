"""End-to-end smoke tests: every public task runs a full episode locally.

These replace the former print-only ``smoke_test.py`` / ``smoke_scenarios.py``
scripts with assertions on the episode contract.
"""

import math
from pathlib import Path

import pytest
import yaml

from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment
from parkinsons_Motor.tasks.registry import TASK_REGISTRY

MANIFEST = Path(__file__).resolve().parents[1] / "openenv.yaml"
PUBLIC_TASKS = [task["id"] for task in yaml.safe_load(MANIFEST.read_text())["tasks"]]
SEED = 11


@pytest.fixture(scope="module")
def env() -> ParkinsonsMotorEnvironment:
    return ParkinsonsMotorEnvironment()


def test_manifest_lists_ten_tasks() -> None:
    assert len(PUBLIC_TASKS) == 10
    assert len(set(PUBLIC_TASKS)) == len(PUBLIC_TASKS)


@pytest.mark.parametrize("task_id", PUBLIC_TASKS)
def test_manifest_task_is_registered(task_id: str) -> None:
    assert task_id in TASK_REGISTRY


@pytest.mark.parametrize("task_id", PUBLIC_TASKS)
def test_episode_runs_to_completion(env: ParkinsonsMotorEnvironment, task_id: str) -> None:
    obs = env.reset(task_id=task_id, seed=SEED)
    n_steps = obs.metadata["episode_steps"]
    assert n_steps > 0

    rewards = []
    for _ in range(n_steps):
        obs = env.step(
            ParkinsonsMotorAction(
                motor_command=obs.target_output,
                dbs_amplitude=1.0,
                dbs_pulse_width=0.13,
            )
        )
        rewards.append(obs.reward or 0.0)
        if obs.done:
            break

    assert obs.done, f"{task_id} did not finish within episode_steps={n_steps}"
    assert len(rewards) <= n_steps
    assert all(math.isfinite(r) for r in rewards)
    assert 0.0 <= obs.grader_score <= 1.0
    assert isinstance(obs.episode_success, bool)
