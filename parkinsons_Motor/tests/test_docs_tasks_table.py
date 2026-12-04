"""docs/TASKS.md's constant-policy table must match what the environment produces."""

import re
from pathlib import Path

import pytest

from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

DOC = (Path(__file__).resolve().parents[2] / "docs" / "TASKS.md").read_text(encoding="utf-8")
HEADER = re.search(r"^\| Task \| (seed \d+(?: \| seed \d+)*) \|", DOC, re.M)
SEEDS = [int(s.split()[1]) for s in HEADER.group(1).split(" | ")]


def documented_row(task_id: str) -> list[float]:
    row = re.search(rf"^\| `{task_id}` \| ([0-9. |]+?) \| \*\*", DOC, re.M)
    return [float(x) for x in row.group(1).split(" | ")]


def constant_policy_score(task_id: str, seed: int) -> float:
    env = ParkinsonsMotorEnvironment()
    obs = env.reset(task_id=task_id, seed=seed)
    while not obs.done:
        obs = env.step(
            ParkinsonsMotorAction(
                motor_command=obs.target_output, dbs_amplitude=1.0, dbs_pulse_width=0.13
            )
        )
    return obs.grader_score


def test_table_lists_five_seeds() -> None:
    assert len(SEEDS) == 5


@pytest.mark.parametrize("task_id", ["easy", "medium", "hard"])
def test_constant_policy_row_matches_environment(task_id: str) -> None:
    documented = documented_row(task_id)
    actual = [round(constant_policy_score(task_id, seed), 3) for seed in SEEDS]
    assert documented == actual
