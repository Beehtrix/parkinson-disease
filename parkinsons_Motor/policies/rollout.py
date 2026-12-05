"""Run a policy for one episode in-process (no server, no network)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

from .base import Policy

if TYPE_CHECKING:
    from parkinsons_Motor.training.trajectory import DBSTrajectory

# Fields that are the same on every step of an episode: a recorded trajectory
# stores them once, in its metadata, instead of on every step.
EPISODE_CONSTANT_FIELDS = ("event_schedule_summary",)
EPISODE_CONSTANT_METADATA = ("task_description", "patient_profile_description", "event_schedule")


def _step_observation(obs) -> dict[str, Any]:
    data = obs.model_dump(exclude=set(EPISODE_CONSTANT_FIELDS))
    meta = dict(data.get("metadata") or {})
    for key in EPISODE_CONSTANT_METADATA:
        meta.pop(key, None)
    data["metadata"] = meta
    return data


@dataclass
class EpisodeResult:
    policy: str
    task_id: str
    seed: int | None
    patient_profile_id: str
    score: float
    success: bool
    n_steps: int
    total_reward: float
    privileged: bool = False
    score_details: dict[str, Any] = field(default_factory=dict)
    trajectory: DBSTrajectory | None = field(default=None, repr=False)

    def to_dict(self) -> dict[str, Any]:
        """Summary fields only; the step-by-step trajectory is saved separately."""
        return {k: v for k, v in self.__dict__.items() if k != "trajectory"}


def run_episode(
    policy: Policy,
    task_id: str,
    seed: int | None,
    *,
    patient_profile_id: str | None = None,
    env: ParkinsonsMotorEnvironment | None = None,
    record: bool = False,
) -> EpisodeResult:
    """Play ``policy`` on ``task_id`` until the episode ends and return the grade.

    ``record=True`` also keeps every action and observation as a
    :class:`~parkinsons_Motor.training.trajectory.DBSTrajectory`.
    """
    env = env or ParkinsonsMotorEnvironment()
    obs = env.reset(task_id=task_id, seed=seed, patient_profile_id=patient_profile_id)
    policy.reset(task_id, seed)
    traj = None
    if record:
        from parkinsons_Motor.training.trajectory import DBSTrajectory

        constant = {k: getattr(obs, k, None) for k in EPISODE_CONSTANT_FIELDS}
        constant.update({k: obs.metadata.get(k) for k in EPISODE_CONSTANT_METADATA})
        traj = DBSTrajectory(
            episode_id=f"{task_id}-{seed}-{policy.name}",
            task_id=task_id,
            seed=seed,
            policy=policy.name,
            metadata={"patient_profile_id": obs.metadata.get("patient_profile_id"), **constant},
        )
    n_steps, total_reward = 0, 0.0
    while not obs.done:
        action = policy.act(obs)
        obs = env.step(action)
        n_steps += 1
        total_reward += float(obs.reward or 0.0)
        if traj is not None:
            traj.add_step(
                action.model_dump(), _step_observation(obs), float(obs.reward or 0.0), obs.done
            )
    return EpisodeResult(
        policy=policy.name,
        task_id=task_id,
        seed=seed,
        patient_profile_id=obs.metadata["patient_profile_id"],
        score=float(obs.grader_score),
        success=bool(obs.episode_success),
        n_steps=n_steps,
        total_reward=total_reward,
        privileged=policy.privileged,
        score_details=obs.metadata.get("score_details", {}),
        trajectory=traj,
    )
