"""Clinical event scheduling: schedules are well-formed, seeded, and drive active_events."""

from pathlib import Path

import pytest
import yaml

from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

MANIFEST = Path(__file__).resolve().parents[1] / "openenv.yaml"
PUBLIC_TASKS = [task["id"] for task in yaml.safe_load(MANIFEST.read_text())["tasks"]]
SEEDS = (0, 11, 42)


def schedule(task_id: str, seed: int) -> tuple[list[dict], int]:
    obs = ParkinsonsMotorEnvironment().reset(task_id=task_id, seed=seed)
    return list(obs.event_schedule_summary), obs.metadata["episode_steps"]


@pytest.mark.parametrize("task_id", PUBLIC_TASKS)
@pytest.mark.parametrize("seed", SEEDS)
def test_schedule_is_well_formed(task_id: str, seed: int) -> None:
    events, n_steps = schedule(task_id, seed)
    for event in events:
        assert 0 <= event["start_step"] < event["end_step"] <= n_steps, event
        assert 0.0 < event["intensity"] <= 1.0, event


@pytest.mark.parametrize("task_id", PUBLIC_TASKS)
def test_schedule_is_determined_by_the_seed(task_id: str) -> None:
    assert schedule(task_id, 5) == schedule(task_id, 5)


def test_some_tasks_schedule_events() -> None:
    # Guards the other tests from passing vacuously if scheduling stopped working.
    assert any(schedule(t, s)[0] for t in PUBLIC_TASKS for s in SEEDS)


@pytest.mark.parametrize("task_id", ["hard", "exercise_bout", "medication_interaction"])
@pytest.mark.parametrize("seed", SEEDS)
def test_active_events_follow_the_schedule(task_id: str, seed: int) -> None:
    """An event scheduled (start, end) is active on steps start+1 .. end."""
    env = ParkinsonsMotorEnvironment()
    obs = env.reset(task_id=task_id, seed=seed)
    events = list(obs.event_schedule_summary)
    while not obs.done:
        obs = env.step(
            ParkinsonsMotorAction(
                motor_command=obs.target_output, dbs_amplitude=1.0, dbs_pulse_width=0.13
            )
        )
        step = obs.metadata["step"]
        expected = {e["event_type"] for e in events if e["start_step"] < step <= e["end_step"]}
        assert set(obs.active_events) == expected, f"step {step}"
