"""Tests for the GRPO rollout factory in parkinsons_Motor.train.

These run without torch or a GPU: the episode rollout is stubbed so only the
bookkeeping in ``rollout_func`` is exercised.
"""

from types import SimpleNamespace

import parkinsons_Motor.train as train


class _FakeIds(list):
    def tolist(self):
        return list(self)


class _FakeTokenizer:
    def __call__(self, text, return_tensors=None):
        return SimpleNamespace(input_ids=[_FakeIds([101, 102])])


def test_failed_episode_emits_placeholder_row(monkeypatch):
    """An env failure before any step must yield one aligned penalty row, not crash."""
    monkeypatch.setattr(train, "torch", object())  # only needs to be non-None
    monkeypatch.setattr(
        train,
        "rollout_episode",
        lambda *args, **kwargs: train.Trajectory(task_id="easy", seed=0, env_error="boom"),
    )
    rollout_func = train.make_rollout_func(
        "http://unused",
        [("easy", 0)],
        max_turns_per_task={"easy": 3},
        num_generations=2,
    )
    trainer = SimpleNamespace(model=object(), processing_class=_FakeTokenizer())

    results = rollout_func(["p1", "p2"], trainer)

    assert results["prompt_ids"] == [[101, 102], [101, 102]]
    assert results["completion_ids"] == [[101, 102], [101, 102]]
    assert results["reward_total"] == [train.ENVIRONMENT_ERROR_PENALTY] * 2
    assert results["episode_success"] == [0, 0]
