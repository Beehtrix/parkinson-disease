"""Scripted baseline policies.

``no_dbs``, the constant policies, ``safety_aware`` and ``reference`` are the
policies behind ``outputs/benchmark/benchmark_eval.*``; they moved here from
``evaluation/eval_suite.py`` unchanged. ``heuristic`` is the clinical-priority
rule set the LLM prompt describes (``train.heuristic_action``).
"""

from __future__ import annotations

from collections.abc import Callable

from parkinsons_Motor.core.models import ParkinsonsMotorAction, ParkinsonsMotorObservation


def no_dbs_policy(obs) -> ParkinsonsMotorAction:
    return ParkinsonsMotorAction(
        motor_command=obs.target_output,
        dbs_amplitude=0.0,
        dbs_pulse_width=0.06,
    )


def constant_policy(amp: float, pw: float, gain: float = 1.0) -> Callable:
    def _policy(obs) -> ParkinsonsMotorAction:
        cmd = max(-1.0, min(1.0, obs.target_output * gain))
        return ParkinsonsMotorAction(
            motor_command=cmd,
            dbs_amplitude=amp,
            dbs_pulse_width=pw,
        )

    return _policy


def safety_aware_policy(obs) -> ParkinsonsMotorAction:
    beta = obs.beta_arv
    tremor = obs.tremor_arv
    side = obs.side_effect_load
    task = obs.task_id

    if task == "easy":
        amp = 0.08 + 0.08 * (beta > 0.68) + 0.04 * max(beta - 0.72, 0.0)
        amp -= 0.18 * max(side - 0.22, 0.0)
        pw = 0.07
    elif task == "medium":
        amp = 1.60
        pw = 0.12
    elif task == "fragile_patient":
        amp = 0.26 + 0.12 * beta + 0.08 * tremor - 0.35 * max(side - 0.18, 0.0)
        pw = 0.08
    elif task == "refractory_patient":
        amp = 0.30 + 0.14 * beta + 0.10 * tremor - 0.20 * max(side - 0.26, 0.0)
        pw = 0.08
    elif task == "hard":
        amp = 1.5018531270975986 + 0.2788883528077374 * beta + 0.1425726032821526 * tremor
        if side > 0.3055597938808898:
            amp -= 1.6639934475532732 * (side - 0.3055597938808898)
        if side > 0.5034375079931643:
            amp *= 0.6338459016108212
        pw = 0.09481476382603633
    else:
        amp = 0.50 + 0.45 * beta + 0.22 * tremor - 0.50 * max(side - 0.28, 0.0)
        pw = 0.09 + 0.015 * (beta + tremor)

    amp = max(0.0, min(5.0, amp))
    pw = max(0.06, min(0.20, pw))
    if task == "medium":
        cmd_gain = 1.15
    elif task == "fragile_patient":
        cmd_gain = 1.0 + 0.28 * beta + 0.18 * tremor - 0.08 * side
    elif task == "refractory_patient":
        cmd_gain = 1.0 + 0.30 * beta + 0.20 * tremor - 0.04 * side
    elif task == "hard":
        cmd_gain = 1.0 + 0.4894260933407289 * beta + 0.3446252762938653 * tremor
    else:
        cmd_gain = 1.0 + 0.45 * beta + 0.35 * tremor - 0.08 * side
    cmd = max(-1.0, min(1.0, obs.target_output * cmd_gain))
    return ParkinsonsMotorAction(
        motor_command=cmd,
        dbs_amplitude=amp,
        dbs_pulse_width=pw,
    )


def reference_policy(obs) -> ParkinsonsMotorAction:
    """Oracle: blends in the hidden ground-truth amplitude from ``metadata``."""
    gt_amp = float(obs.metadata.get("ground_truth_dbs_ma", 0.0))
    beta = obs.beta_arv
    tremor = obs.tremor_arv
    side = obs.side_effect_load
    amp = 0.55 * gt_amp + 0.45 * (0.30 + 0.80 * beta + 0.35 * tremor) - 0.30 * side
    pw = 0.08 + 0.02 * beta + 0.02 * tremor
    cmd = max(-1.0, min(1.0, obs.target_output * (1.0 + 0.25 * beta + 0.20 * tremor)))
    return ParkinsonsMotorAction(
        motor_command=cmd,
        dbs_amplitude=max(0.0, min(5.0, amp)),
        dbs_pulse_width=max(0.06, min(0.20, pw)),
    )


class HeuristicPolicy:
    """Clinical-priority heuristic; remembers the last amplitude to limit jumps."""

    name = "heuristic"
    privileged = False
    description = "Rule set from the LLM system prompt; amplitude moves at most 0.3 mA per step."

    def __init__(self) -> None:
        self._task_id = "easy"
        self._last_amp: float | None = None

    def reset(self, task_id: str, seed: int | None) -> None:
        self._task_id = task_id
        self._last_amp = None

    def act(self, obs: ParkinsonsMotorObservation) -> ParkinsonsMotorAction:
        from parkinsons_Motor.train import heuristic_action

        action = heuristic_action(obs, task_id=self._task_id, last_amp=self._last_amp)
        self._last_amp = action.dbs_amplitude
        return action
