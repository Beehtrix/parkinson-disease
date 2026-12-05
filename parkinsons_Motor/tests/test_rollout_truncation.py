"""Episodes cut short by ``max_turns`` must be flagged, not silently scored 0.0.

The grader only scores an episode when it ends. These tests drive the real
rollout loop against a local server with a stub LLM (constant 1.0 mA), so they
run without torch or a GPU.
"""

import logging

import pytest

import parkinsons_Motor.train as train
from parkinsons_Motor.tasks.registry import TASK_REGISTRY
from parkinsons_Motor.training.llm_eval import evaluate_model_on_task


class _StubTokenizer:
    def apply_chat_template(self, messages, **_):
        return "\n".join(m["content"] for m in messages)


@pytest.fixture
def stub_llm(monkeypatch):
    monkeypatch.setattr(
        train, "llm_generate", lambda *a, **k: ('{"dbs_amplitude": 1.0}', None, None)
    )


def test_resolve_max_turns_defaults_to_the_task_length():
    for task_id, task in TASK_REGISTRY.items():
        assert train.resolve_max_turns(task_id, None) == task.n_steps


def test_resolve_max_turns_needs_a_cap_for_unknown_tasks():
    with pytest.raises(ValueError, match="max_turns is required"):
        train.resolve_max_turns("no_such_task", None)
    assert train.resolve_max_turns("no_such_task", 5) == 5


def test_short_cap_is_logged(caplog):
    with caplog.at_level(logging.WARNING, logger="parkinsons_Motor.train"):
        train.resolve_max_turns("hard", 30)
    assert "shorter than task 'hard' (150 steps)" in caplog.text


def test_default_rollout_plays_the_whole_task_and_is_graded(server_url, stub_llm):
    traj = train.rollout_episode(None, _StubTokenizer(), server_url, task_id="easy", seed=101)
    assert traj.n_steps == TASK_REGISTRY["easy"].n_steps
    assert not traj.truncated
    assert traj.grader_score > 0.0


def test_capped_rollout_is_flagged_as_truncated(server_url, stub_llm):
    traj = train.rollout_episode(
        None, _StubTokenizer(), server_url, task_id="easy", seed=101, max_turns=10
    )
    assert traj.n_steps == 10
    assert traj.truncated
    assert traj.grader_score == 0.0
    assert traj.to_dict()["truncated"] is True


def test_evaluation_counts_truncated_episodes(server_url, stub_llm):
    full = evaluate_model_on_task(None, _StubTokenizer(), server_url, "easy", [101])
    capped = evaluate_model_on_task(None, _StubTokenizer(), server_url, "easy", [101], max_turns=10)
    assert full["n_truncated"] == 0 and full["mean_score"] > 0.0
    assert capped["n_truncated"] == 1 and capped["mean_score"] == 0.0
