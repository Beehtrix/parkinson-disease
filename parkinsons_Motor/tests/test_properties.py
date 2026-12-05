"""Property-based tests: invariants that must hold for any valid action sequence.

Hypothesis draws a task, a seed and a short action pattern (cycled until the
episode ends) from the full valid action space, then checks the environment
never produces non-finite or out-of-range values, always ends on time, and
grades consistently.
"""

import math

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from parkinsons_Motor.core.models import ParkinsonsMotorAction
from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment
from parkinsons_Motor.tasks.registry import TASK_REGISTRY

TASKS = sorted({task.task_id for task in TASK_REGISTRY.values()})

actions = st.builds(
    ParkinsonsMotorAction,
    motor_command=st.floats(-1.0, 1.0),
    dbs_amplitude=st.floats(0.0, 5.0),
    dbs_pulse_width=st.floats(0.06, 0.20),
    dbs_frequency=st.floats(60.0, 185.0),
)
patterns = st.lists(actions, min_size=1, max_size=6)
PROPERTY_SETTINGS = settings(
    max_examples=30, deadline=None, suppress_health_check=[HealthCheck.too_slow]
)


def play(task_id: str, seed: int, pattern: list[ParkinsonsMotorAction]):
    env = ParkinsonsMotorEnvironment()
    observations = [env.reset(task_id=task_id, seed=seed)]
    while not observations[-1].done:
        observations.append(env.step(pattern[(len(observations) - 1) % len(pattern)]))
    return observations


def numeric_fields(obs) -> dict[str, float]:
    return {
        k: v
        for k, v in obs.model_dump(exclude={"metadata"}).items()
        if isinstance(v, (int, float)) and not isinstance(v, bool)
    }


@PROPERTY_SETTINGS
@given(task_id=st.sampled_from(TASKS), seed=st.integers(0, 2**16), pattern=patterns)
def test_any_valid_policy_gives_finite_observations_and_rewards(task_id, seed, pattern):
    for obs in play(task_id, seed, pattern):
        for name, value in numeric_fields(obs).items():
            assert math.isfinite(value), f"{name}={value}"
        assert obs.reward is None or math.isfinite(obs.reward)


@PROPERTY_SETTINGS
@given(task_id=st.sampled_from(TASKS), seed=st.integers(0, 2**16), pattern=patterns)
def test_every_episode_ends_on_time_with_a_consistent_grade(task_id, seed, pattern):
    observations = play(task_id, seed, pattern)
    task, final = TASK_REGISTRY[task_id], observations[-1]
    assert len(observations) - 1 == task.n_steps
    assert not any(o.done for o in observations[:-1])
    assert 0.0 <= final.grader_score <= 1.0
    assert final.episode_success == (final.grader_score >= task.success_threshold)


@PROPERTY_SETTINGS
@given(task_id=st.sampled_from(TASKS), seed=st.integers(0, 2**16), pattern=patterns)
def test_same_seed_and_actions_give_the_same_episode(task_id, seed, pattern):
    first = [o.model_dump() for o in play(task_id, seed, pattern)]
    second = [o.model_dump() for o in play(task_id, seed, pattern)]
    assert first == second
