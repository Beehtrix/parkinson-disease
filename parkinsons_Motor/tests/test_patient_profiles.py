"""Patient profiles: the registry, and which profiles each task draws."""

import dataclasses
from pathlib import Path

import pytest
import yaml

from parkinsons_Motor.core.patient_profiles import PatientProfile, get_profile, get_profiles
from parkinsons_Motor.patient_profiles import PROFILE_REGISTRY
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment
from parkinsons_Motor.tasks.registry import TASK_REGISTRY

MANIFEST = Path(__file__).resolve().parents[1] / "openenv.yaml"
PUBLIC_TASKS = [task["id"] for task in yaml.safe_load(MANIFEST.read_text())["tasks"]]
SCALE_FIELDS = [
    f.name
    for f in dataclasses.fields(PatientProfile)
    if f.name not in ("profile_id", "description")
]


def test_the_four_documented_profiles_exist() -> None:
    assert set(PROFILE_REGISTRY) == {"balanced", "responsive", "fragile", "refractory"}


def test_balanced_is_the_nominal_patient() -> None:
    balanced = get_profile("balanced")
    for name in ("beta_scale", "tremor_scale", "force_scale", "entrainment_scale", "max_amp_scale"):
        assert getattr(balanced, name) == 1.0, name


@pytest.mark.parametrize("profile_id", sorted(PROFILE_REGISTRY))
def test_coefficients_are_positive_and_moderate(profile_id: str) -> None:
    profile = get_profile(profile_id)
    for name in SCALE_FIELDS:
        value = getattr(profile, name)
        assert 0.0 < value <= 3.0, f"{profile_id}.{name} = {value}"


def test_unknown_profile_raises_a_helpful_error() -> None:
    with pytest.raises(ValueError, match="Available"):
        get_profile("nonexistent")


def test_get_profiles_preserves_order() -> None:
    ids = ["refractory", "balanced"]
    assert [p.profile_id for p in get_profiles(ids)] == ids


@pytest.mark.parametrize("task_id", PUBLIC_TASKS)
def test_every_task_draws_only_its_allowed_profiles(task_id: str) -> None:
    allowed = set(TASK_REGISTRY[task_id].patient_profile_ids)
    assert allowed <= set(PROFILE_REGISTRY)
    env = ParkinsonsMotorEnvironment()
    drawn = {env.reset(task_id=task_id, seed=s).metadata["patient_profile_id"] for s in range(12)}
    assert drawn <= allowed


def test_personalization_task_covers_all_profiles() -> None:
    env = ParkinsonsMotorEnvironment()
    drawn = {
        env.reset(task_id="personalization_generalization", seed=s).metadata["patient_profile_id"]
        for s in range(40)
    }
    assert drawn == set(PROFILE_REGISTRY)
