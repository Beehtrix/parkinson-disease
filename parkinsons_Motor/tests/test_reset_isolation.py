"""reset() starts every episode from the same state, whatever the previous episode did."""

import pytest

from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

ACTION = ParkinsonsMotorAction(
    motor_command=0.3, dbs_amplitude=1.5, dbs_pulse_width=0.09, dbs_frequency=90.0
)


def _first_step(env):
    env.reset(task_id="hard", seed=5)
    return env.step(ACTION).model_dump(exclude={"metadata"})


@pytest.mark.parametrize("frequency", [60.0, 130.0, 185.0])
def test_a_reused_environment_matches_a_fresh_one(frequency):
    used = ParkinsonsMotorEnvironment()
    used.reset(task_id="medium", seed=1)
    for _ in range(10):
        used.step(
            ParkinsonsMotorAction(
                motor_command=0.5,
                dbs_amplitude=3.0,
                dbs_pulse_width=0.18,
                dbs_frequency=frequency,
            )
        )
    assert _first_step(used) == _first_step(ParkinsonsMotorEnvironment())
