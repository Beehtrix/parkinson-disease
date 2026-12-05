"""End-to-end: the published Python client against a real local server.

Starts ``uvicorn`` on a free localhost port, drives an episode through
``ParkinsonsMotorEnv`` (WebSocket), and checks every observation matches an
in-process run with the same seed. This catches fields the client forgets
to parse, since it maps them by hand with defaults.
"""

from parkinsons_Motor import ParkinsonsMotorEnv
from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

ACTIONS = [
    ParkinsonsMotorAction(motor_command=0.2, dbs_amplitude=amp, dbs_pulse_width=0.13)
    for amp in (0.5, 1.0, 1.5, 2.0, 1.2, 0.8)
]
COMPARED_EXCLUDE = {"metadata"}  # the OpenEnv envelope strips metadata by design


def comparable(obs) -> dict:
    return obs.model_dump(exclude=COMPARED_EXCLUDE)


def test_client_episode_matches_in_process_episode(server_url: str) -> None:
    local = ParkinsonsMotorEnvironment()
    expected = [comparable(local.reset(task_id="medication_interaction", seed=21))]
    expected += [comparable(local.step(action)) for action in ACTIONS]

    with ParkinsonsMotorEnv(base_url=server_url).sync() as client:
        result = client.reset(task_id="medication_interaction", seed=21)
        received = [comparable(result.observation)]
        for action in ACTIONS:
            result = client.step(action)
            received.append(comparable(result.observation))

    assert received == expected
