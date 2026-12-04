"""Agents must never see the privileged ground truth the environment keeps internally.

The environment records the Fleming model's own controller output
(``ground_truth_dbs_ma`` and friends) in observation metadata for analysis and
for the oracle ``reference`` baseline. If it reached agents, a policy could copy
the reference controller and the benchmark would be meaningless.
"""

import json

import pytest
from fastapi.testclient import TestClient

from parkinsons_Motor.server.app import app
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

PRIVILEGED_KEYS = (
    "ground_truth_dbs_ma",
    "ground_truth_force",
    "ground_truth_scheduler_class",
    "ground_truth_beta_ctrl_error",
)
ACTION = {"motor_command": 0.0, "dbs_amplitude": 1.0, "dbs_pulse_width": 0.13}


def assert_no_privileged_fields(payload: object) -> None:
    text = json.dumps(payload)
    for key in PRIVILEGED_KEYS:
        assert key not in text, f"{key} leaked to the agent"


def test_ground_truth_exists_internally() -> None:
    # Guards the test itself: if the keys were renamed, the leak checks would pass vacuously.
    obs = ParkinsonsMotorEnvironment().reset(task_id="medium", seed=0)
    assert set(PRIVILEGED_KEYS) <= set(obs.metadata)


@pytest.mark.parametrize("task_id", ["easy", "medium", "hard", "medication_interaction"])
def test_http_responses_do_not_expose_ground_truth(task_id: str) -> None:
    with TestClient(app) as client:
        assert_no_privileged_fields(
            client.post("/reset", json={"task_id": task_id, "seed": 0}).json()
        )
        assert_no_privileged_fields(client.post("/step", json={"action": ACTION}).json())
        assert_no_privileged_fields(client.get("/state").json())


def test_websocket_messages_do_not_expose_ground_truth() -> None:
    with TestClient(app) as client, client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "reset", "data": {"task_id": "hard", "seed": 0}})
        message = ws.receive_json()
        assert message["type"] == "observation"
        assert_no_privileged_fields(message)
        for _ in range(3):
            ws.send_json({"type": "step", "data": ACTION})
            message = ws.receive_json()
            assert message["type"] == "observation"  # a real step, not an error reply
            assert_no_privileged_fields(message)
