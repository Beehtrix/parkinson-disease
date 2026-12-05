"""Policies for MotorAssistEnv behind one interface.

>>> from parkinsons_Motor.policies import make_policy, run_episode
>>> result = run_episode(make_policy("safety_aware"), "easy", seed=0)
"""

from .base import FunctionPolicy, Policy
from .registry import POLICY_FACTORIES, list_policies, make_policy
from .rollout import EpisodeResult, run_episode

__all__ = [
    "POLICY_FACTORIES",
    "EpisodeResult",
    "FunctionPolicy",
    "Policy",
    "list_policies",
    "make_policy",
    "run_episode",
]
