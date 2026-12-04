"""The state/action reference must document every field agents send or receive."""

import re
from pathlib import Path

import pytest

from parkinsons_Motor.core.models import ParkinsonsMotorAction, ParkinsonsMotorObservation

DOC = Path(__file__).resolve().parents[2] / "docs" / "STATE_ACTION_SPACE.md"
DOCUMENTED = set(re.findall(r"`([a-z_]+)`", DOC.read_text(encoding="utf-8")))
OPENENV_ENVELOPE = {"done", "reward", "metadata"}  # provided by OpenEnv on every message

OBSERVATION_FIELDS = sorted(set(ParkinsonsMotorObservation.model_fields) - OPENENV_ENVELOPE)
ACTION_FIELDS = sorted(set(ParkinsonsMotorAction.model_fields) - OPENENV_ENVELOPE)


@pytest.mark.parametrize("field", OBSERVATION_FIELDS)
def test_observation_field_is_documented(field: str) -> None:
    assert field in DOCUMENTED, f"add `{field}` to docs/STATE_ACTION_SPACE.md"


@pytest.mark.parametrize("field", ACTION_FIELDS)
def test_action_field_is_documented(field: str) -> None:
    assert field in DOCUMENTED, f"add `{field}` to docs/STATE_ACTION_SPACE.md"


def test_documented_field_count_matches_the_model() -> None:
    assert f"{len(OBSERVATION_FIELDS)} observation fields" in DOC.read_text(encoding="utf-8")
