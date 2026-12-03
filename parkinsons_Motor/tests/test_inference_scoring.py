"""Tests for episode scoring in parkinsons_Motor.inference."""

import importlib

import pytest


@pytest.fixture
def inference(monkeypatch):
    # The module resolves LLM credentials at import time; give it a dummy token.
    monkeypatch.setenv("HF_TOKEN", "test-token")
    monkeypatch.setenv("LLM_PROVIDER", "hf")
    import parkinsons_Motor.inference as module

    return importlib.reload(module)


def test_genuine_zero_grader_score_is_kept(inference):
    # A failed episode scored 0.0 by the grader must not be replaced by mean reward.
    assert inference._episode_score(0.0, [0.5, 0.5, 0.49]) == 0.0


def test_positive_grader_score_is_used(inference):
    assert inference._episode_score(0.73, [0.1, 0.2]) == 0.73


def test_ungraded_episode_falls_back_to_clipped_mean_reward(inference):
    assert inference._episode_score(None, [0.2, 0.4]) == pytest.approx(0.3)
    assert inference._episode_score(None, [1.5, 2.5]) == 1.0
    assert inference._episode_score(None, [-1.0]) == 0.0


def test_no_rewards_scores_zero(inference):
    assert inference._episode_score(None, []) == 0.0
