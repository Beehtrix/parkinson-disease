"""Reference rollouts for the golden-score regression test.

``python -m parkinsons_Motor.tests.golden`` regenerates ``tests/data/golden_scores.json``.
Only do that for an intentional change to dynamics, rewards or graders, and say
so in the pull request and CHANGELOG.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
GOLDEN_PATH = Path(__file__).resolve().parent / "data" / "golden_scores.json"
SEEDS = (0, 11, 42)


def public_tasks() -> list[str]:
    manifest = yaml.safe_load((PACKAGE_ROOT / "openenv.yaml").read_text())
    return [task["id"] for task in manifest["tasks"]]


def reference_rollout(env: ParkinsonsMotorEnvironment, task_id: str, seed: int) -> dict:
    """Constant mid-range stimulation that tracks the target: simple and fully deterministic."""
    obs = env.reset(task_id=task_id, seed=seed)
    total_reward = 0.0
    while not obs.done:
        obs = env.step(
            ParkinsonsMotorAction(
                motor_command=obs.target_output,
                dbs_amplitude=1.0,
                dbs_pulse_width=0.13,
            )
        )
        total_reward += obs.reward or 0.0
    return {
        "task_id": task_id,
        "seed": seed,
        "grader_score": obs.grader_score,
        "total_reward": total_reward,
        "episode_success": obs.episode_success,
    }


def compute_all() -> list[dict]:
    env = ParkinsonsMotorEnvironment()
    return [reference_rollout(env, t, s) for t in public_tasks() for s in SEEDS]


if __name__ == "__main__":
    GOLDEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN_PATH.write_text(json.dumps(compute_all(), indent=2) + "\n")
    print(f"wrote {GOLDEN_PATH}")
