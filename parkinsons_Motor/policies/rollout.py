"""Run a policy for one episode in-process (no server, no network)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from parkinsons_Motor.server.parkinsons_Motor_environment import ParkinsonsMotorEnvironment

from .base import Policy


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

    def to_dict(self) -> dict[str, Any]:
        return dict(self.__dict__)


def run_episode(
    policy: Policy,
    task_id: str,
    seed: int | None,
    *,
    patient_profile_id: str | None = None,
    env: ParkinsonsMotorEnvironment | None = None,
) -> EpisodeResult:
    """Play ``policy`` on ``task_id`` until the episode ends and return the grade."""
    env = env or ParkinsonsMotorEnvironment()
    obs = env.reset(task_id=task_id, seed=seed, patient_profile_id=patient_profile_id)
    policy.reset(task_id, seed)
    n_steps, total_reward = 0, 0.0
    while not obs.done:
        obs = env.step(policy.act(obs))
        n_steps += 1
        total_reward += float(obs.reward or 0.0)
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
    )
