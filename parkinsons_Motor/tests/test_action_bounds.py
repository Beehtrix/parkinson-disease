"""Action validation and the stimulation safety ceiling.

The action model encodes clinical parameter ranges; the environment then clamps
stimulation to each task's (and patient's) amplitude ceiling. These tests pin
both layers so an agent can never deliver more than the task allows.
"""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.core.patient_profiles import get_profile
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment
from parkinsons_Motor.tasks.registry import TASK_REGISTRY

MANIFEST = Path(__file__).resolve().parents[1] / "openenv.yaml"
PUBLIC_TASKS = [task["id"] for task in yaml.safe_load(MANIFEST.read_text())["tasks"]]


@pytest.mark.parametrize(
    "field, value",
    [
        ("dbs_amplitude", -0.01),
        ("dbs_amplitude", 5.01),
        ("dbs_pulse_width", 0.059),
        ("dbs_pulse_width", 0.201),
        ("dbs_frequency", 59.9),
        ("dbs_frequency", 185.1),
        ("motor_command", -1.01),
        ("motor_command", 1.01),
        ("dbs_amplitude", float("nan")),
        ("dbs_amplitude", float("inf")),
        ("dbs_frequency", float("nan")),
    ],
)
def test_out_of_range_or_non_finite_actions_are_rejected(field: str, value: float) -> None:
    with pytest.raises(ValidationError):
        ParkinsonsMotorAction(**{field: value})


@pytest.mark.parametrize(
    "kwargs",
    [
        {
            "dbs_amplitude": 0.0,
            "dbs_pulse_width": 0.06,
            "dbs_frequency": 60.0,
            "motor_command": -1.0,
        },
        {
            "dbs_amplitude": 5.0,
            "dbs_pulse_width": 0.20,
            "dbs_frequency": 185.0,
            "motor_command": 1.0,
        },
    ],
)
def test_range_edges_are_accepted(kwargs: dict) -> None:
    ParkinsonsMotorAction(**kwargs)


@pytest.mark.parametrize("task_id", PUBLIC_TASKS)
def test_delivered_amplitude_never_exceeds_task_ceiling(task_id: str) -> None:
    """The effective ceiling is the task maximum scaled by the patient profile."""
    env = ParkinsonsMotorEnvironment()
    obs = env.reset(task_id=task_id, seed=3)
    profile = get_profile(obs.metadata["patient_profile_id"])
    ceiling = TASK_REGISTRY[task_id].max_dbs_amplitude * profile.max_amp_scale
    while not obs.done:
        obs = env.step(
            ParkinsonsMotorAction(
                motor_command=obs.target_output,
                dbs_amplitude=5.0,  # always request the absolute maximum
                dbs_pulse_width=0.20,
                dbs_frequency=185.0,
            )
        )
        assert obs.dbs_amplitude_ma <= ceiling + 1e-9
