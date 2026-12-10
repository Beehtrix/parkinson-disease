"""Smoke test for the rollout-collection CLI (training/rollout_collection.py)."""

import sys

import pytest

from parkinsons_Motor.tasks.registry import TASK_REGISTRY
from parkinsons_Motor.training import rollout_collection
from parkinsons_Motor.training.trajectory import DBSTrajectoryDataset

EASY_EPISODE_STEPS = 36


def test_cli_writes_an_easy_episode_that_loads_back(server_url, tmp_path, monkeypatch, capsys):
    out = tmp_path / "traj"
    monkeypatch.setattr(
        sys,
        "argv",
        ["rollout_collection", "--env-url", server_url, "--episodes", "1",
         "--policy", "heuristic", "--tasks", "easy", "--seeds", "0", "--output-dir", str(out)],
    )  # fmt: skip
    rollout_collection.main()

    dataset = DBSTrajectoryDataset.load_dir(out)
    assert len(dataset) == 1
    trajectory = dataset[0]
    assert (trajectory.task_id, trajectory.seed, trajectory.policy) == ("easy", 0, "heuristic")
    assert trajectory.env_error is None
    assert len(trajectory) == EASY_EPISODE_STEPS
    assert trajectory.steps[-1].done
    assert "Dataset summary" in capsys.readouterr().out


def test_collect_trajectories_with_the_constant_policy(server_url, tmp_path):
    dataset = rollout_collection.collect_trajectories(
        server_url, episodes=1, policy="constant", tasks=["easy"], seeds=[0], output_dir=tmp_path
    )
    assert len(dataset) == 1
    assert len(DBSTrajectoryDataset.load_dir(tmp_path)) == 1
    amplitudes = set(dataset[0].amplitudes())
    assert len(amplitudes) == 1  # the constant policy never changes its amplitude
    assert len(dataset[0]) == EASY_EPISODE_STEPS


def _collect_hard(server_url, tmp_path, monkeypatch, *extra):
    argv = ["rollout_collection", "--env-url", server_url, "--episodes", "1", "--policy", "constant",
            "--tasks", "hard", "--seeds", "0", "--output-dir", str(tmp_path), *extra]  # fmt: skip
    monkeypatch.setattr(sys, "argv", argv)
    rollout_collection.main()
    return DBSTrajectoryDataset.load_dir(tmp_path)[0]


def _parse(monkeypatch, *extra):
    monkeypatch.setattr(sys, "argv", ["rollout_collection", "--env-url", "http://unused", *extra])
    return rollout_collection._parse_args()


@pytest.mark.parametrize("task_id", ["easy", "medium", "hard"])
def test_default_step_caps_are_the_registry_episode_lengths(task_id, monkeypatch):
    caps = rollout_collection._step_caps(_parse(monkeypatch))
    assert caps[task_id] == TASK_REGISTRY[task_id].n_steps


def test_an_explicit_step_cap_overrides_only_its_own_task(monkeypatch):
    caps = rollout_collection._step_caps(_parse(monkeypatch, "--max-steps-hard", "20"))
    assert caps["hard"] == 20
    assert caps["easy"] == TASK_REGISTRY["easy"].n_steps


def test_the_default_hard_collection_runs_to_the_terminal_grader(server_url, tmp_path, monkeypatch):
    trajectory = _collect_hard(server_url, tmp_path, monkeypatch)
    assert len(trajectory) == TASK_REGISTRY["hard"].n_steps
    assert trajectory.steps[-1].done and trajectory.env_error is None


def test_an_explicit_short_cap_stops_the_episode_early(server_url, tmp_path, monkeypatch):
    trajectory = _collect_hard(server_url, tmp_path, monkeypatch, "--max-steps-hard", "20")
    assert len(trajectory) == 20
    assert not trajectory.steps[-1].done
