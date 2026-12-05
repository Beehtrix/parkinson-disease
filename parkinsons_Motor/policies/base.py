"""The policy interface every MotorAssistEnv controller implements."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol, runtime_checkable

from parkinsons_Motor.core.models import ParkinsonsMotorAction, ParkinsonsMotorObservation


@runtime_checkable
class Policy(Protocol):
    """A controller that maps observations to stimulation settings.

    ``reset`` is called once before each episode, ``act`` once per step.
    ``privileged`` marks policies that read hidden simulator state (for example
    the ground-truth amplitude in ``metadata``): their scores are oracle upper
    bounds, not baselines a deployable controller could reach.
    """

    name: str
    privileged: bool

    def reset(self, task_id: str, seed: int | None) -> None: ...

    def act(self, obs: ParkinsonsMotorObservation) -> ParkinsonsMotorAction: ...


class FunctionPolicy:
    """A stateless policy built from an ``obs -> action`` function."""

    def __init__(
        self,
        name: str,
        fn: Callable[[ParkinsonsMotorObservation], ParkinsonsMotorAction],
        *,
        privileged: bool = False,
        description: str = "",
    ) -> None:
        self.name = name
        self.privileged = privileged
        self.description = description
        self._fn = fn

    def reset(self, task_id: str, seed: int | None) -> None:
        return None

    def act(self, obs: ParkinsonsMotorObservation) -> ParkinsonsMotorAction:
        return self._fn(obs)

    def __repr__(self) -> str:
        return f"FunctionPolicy({self.name!r}, privileged={self.privileged})"
