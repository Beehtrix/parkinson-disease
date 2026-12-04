"""Reproducibility guarantees: a (task, seed) pair fully determines an episode.

Reported benchmark numbers rely on these properties, so they are tested
explicitly rather than assumed.
"""

from pathlib import Path

import pytest
import yaml

from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

MANIFEST = Path(__file__).resolve().parents[1] / "openenv.yaml"
PUBLIC_TASKS = [task["id"] for task in yaml.safe_load(MANIFEST.read_text())["tasks"]]


def rollout(env: ParkinsonsMotorEnvironment, task_id: str, seed: int | None) -> list[dict]:
    """Run one episode with a fixed, observation-dependent policy and record it."""
    obs = env.reset(task_id=task_id, seed=seed)
    trace = [obs.model_dump()]
    while not obs.done:
        amplitude = 1.5 if obs.tremor_arv > 0.3 else 0.8  # depends on state, so drift shows up
        obs = env.step(
            ParkinsonsMotorAction(
                motor_command=obs.target_output,
                dbs_amplitude=amplitude,
                dbs_pulse_width=0.13,
            )
        )
        trace.append(obs.model_dump())
    return trace


@pytest.mark.parametrize("task_id", PUBLIC_TASKS)
def test_same_seed_same_episode_across_fresh_envs(task_id: str) -> None:
    first = rollout(ParkinsonsMotorEnvironment(), task_id, seed=123)
    second = rollout(ParkinsonsMotorEnvironment(), task_id, seed=123)
    assert first == second


def test_no_state_leaks_between_episodes() -> None:
    reference = rollout(ParkinsonsMotorEnvironment(), "hard", seed=5)

    env = ParkinsonsMotorEnvironment()
    rollout(env, "medication_interaction", seed=99)  # unrelated episode first
    rollout(env, "easy", seed=1)
    assert rollout(env, "hard", seed=5) == reference


def test_different_seeds_give_different_episodes() -> None:
    env = ParkinsonsMotorEnvironment()
    assert rollout(env, "hard", seed=1) != rollout(env, "hard", seed=2)


def test_unseeded_resets_are_reproducible_for_a_fresh_env() -> None:
    def two_unseeded_episodes() -> list[list[dict]]:
        env = ParkinsonsMotorEnvironment()
        return [rollout(env, "medium", seed=None), rollout(env, "medium", seed=None)]

    first, second = two_unseeded_episodes()
    assert first != second  # consecutive unseeded episodes differ ...
    assert two_unseeded_episodes() == [first, second]  # ... but the sequence is reproducible
