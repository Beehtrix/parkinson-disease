"""Connectivity test for the hosted Hugging Face Space (opt-in: ``--run-network``)."""

import pytest

from parkinsons_Motor import ParkinsonsMotorEnv


@pytest.mark.network
def test_remote() -> None:
    print("Connecting to HF Space...")
    with ParkinsonsMotorEnv(
        base_url="https://virustechhacks-parkinsons-motor.hf.space"
    ).sync() as env:
        print("Connected! Resetting easy task...")
        result = env.reset(task_id="easy")
        print(f"Success! Remote beta_arv: {result.observation.beta_arv}")
        print(f"Success! Remote tremor_arv: {result.observation.tremor_arv}")


if __name__ == "__main__":
    test_remote()
