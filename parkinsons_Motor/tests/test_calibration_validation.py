"""Validate the calibration layer against the raw Fleming et al. (2023) model outputs.

The environment claims to be anchored to the Fleming motor-network simulation.
These tests recompute the calibrated quantities independently from the shipped
CSV/TXT files and check the calibrator reproduces them.
"""

import numpy as np
import pytest

import parkinsons_Motor.brain_calibrator as calibrator
from parkinsons_Motor.core.models import ParkinsonsMotorAction


def raw(name: str) -> np.ndarray:
    return np.loadtxt(calibrator._RESULTS / f"{name}.csv")


@pytest.fixture(scope="module")
def state() -> calibrator.CalibratedBrainState:
    return calibrator.calibrate()


def test_timeline_follows_the_symptom_sample_times(state) -> None:
    times = raw("Motor_Symptom_Sample_Times")
    assert len(state.timeline) == len(times) == 100
    np.testing.assert_allclose([w.t_s for w in state.timeline], times)
    assert np.all(np.diff(times) > 0)


@pytest.mark.parametrize(
    "field, csv",
    [
        ("beta_arv", "beta_ARV_Observer_values"),
        ("tremor_arv", "tremor_ARV_Observer_values"),
        ("semg_arv", "sEMG_ARV_Observer_values"),
    ],
)
def test_biomarkers_are_the_model_outputs_normalised_by_their_maximum(state, field, csv) -> None:
    values = raw(csv)
    expected = values / values.max()
    np.testing.assert_allclose([getattr(w, field) for w in state.timeline], expected, atol=1e-6)
    assert max(getattr(w, field) for w in state.timeline) == pytest.approx(1.0)


def test_entrainment_surface_matches_the_published_sweep(state) -> None:
    ent = np.loadtxt(calibrator._PARK_SEN / "Collaterals_Entrained_values.txt", delimiter=",")
    assert state.dbs_entrainment.shape == (12, 15)
    np.testing.assert_allclose(state.dbs_entrainment, ent / 100.0)  # percent -> fraction
    assert state.dbs_entrainment.min() >= 0.0
    assert state.dbs_entrainment.max() <= 1.0


def test_sweep_axes_match_the_action_space_bounds(state) -> None:
    """The action limits are exactly the range the Fleming sweep covers (no extrapolation)."""
    amps, pws = state.dbs_amplitudes_ma, state.dbs_pulse_widths_ms
    assert len(amps) == 12 and len(pws) == 15
    assert np.all(np.diff(amps) > 0) and np.all(np.diff(pws) > 0)
    fields = ParkinsonsMotorAction.model_fields
    amp_bounds = {m.__class__.__name__: m for m in fields["dbs_amplitude"].metadata}
    pw_bounds = {m.__class__.__name__: m for m in fields["dbs_pulse_width"].metadata}
    assert amps[0] == amp_bounds["Ge"].ge and amps[-1] == amp_bounds["Le"].le
    assert pws[0] == pytest.approx(pw_bounds["Ge"].ge) and pws[-1] == pytest.approx(
        pw_bounds["Le"].le
    )


def test_healthy_force_reference_matches_the_force_trace(state) -> None:
    # healthy_force_mn is the peak force of the full-resolution simulation; the shipped
    # trace is downsampled x100, so its maximum is within a few mN of that peak.
    assert state.healthy_force_mn == pytest.approx(raw("Force_amplitude_values").max(), rel=1e-4)
    assert all(0.0 <= w.force_preserved <= 1.0 for w in state.timeline)
