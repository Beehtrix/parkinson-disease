"""The viewer's demo API: start a session, stream it as server-sent events, stop it."""

import json

import pytest
from fastapi.testclient import TestClient

from parkinsons_Motor.server.app import app


@pytest.fixture
def client(monkeypatch):
    # Without credentials the demo uses its local heuristic controller (no network).
    for var in ("OPENAI_API_KEY", "API_KEY", "HF_TOKEN"):
        monkeypatch.delenv(var, raising=False)
    with TestClient(app) as test_client:
        yield test_client


def read_events(client, session_id: str) -> list[tuple[str, dict]]:
    events, current = [], None
    with client.stream("GET", f"/viewer/api/demo/stream/{session_id}") as response:
        assert response.headers["content-type"].startswith("text/event-stream")
        for line in response.iter_lines():
            if line.startswith("event:"):
                current = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                events.append((current, json.loads(line[5:])))
    return events


def test_demo_streams_reset_steps_and_done(client) -> None:
    session_id = client.post(
        "/viewer/api/demo/start", json={"task_id": "easy", "step_delay_ms": 0, "max_steps": 4}
    ).json()["session_id"]

    events = read_events(client, session_id)

    assert [name for name, _ in events] == ["reset", "step", "step", "step", "step", "done"]
    done = events[-1][1]
    assert done["task_id"] == "easy"
    assert "heuristic" in done["agent_runtime"]
    assert isinstance(done["success"], bool)


def test_finished_session_is_removed(client) -> None:
    session_id = client.post(
        "/viewer/api/demo/start", json={"step_delay_ms": 0, "max_steps": 1}
    ).json()["session_id"]
    read_events(client, session_id)
    assert read_events(client, session_id) == [("error", {"message": "unknown session"})]


def test_unknown_session(client) -> None:
    assert client.post("/viewer/api/demo/stop/nope").json() == {"stopped": False}
    assert read_events(client, "nope") == [("error", {"message": "unknown session"})]


@pytest.mark.parametrize(
    "payload",
    [{"step_delay_ms": -1}, {"step_delay_ms": 2501}, {"max_steps": 0}, {"max_steps": 101}],
)
def test_start_validates_its_parameters(client, payload) -> None:
    assert client.post("/viewer/api/demo/start", json=payload).status_code == 422


@pytest.mark.parametrize(
    "alias, public_id", [("beta_suppression", "easy"), ("rescue_phase", "medium")]
)
def test_legacy_task_ids_run_the_public_task(client, alias: str, public_id: str) -> None:
    session_id = client.post(
        "/viewer/api/demo/start", json={"task_id": alias, "step_delay_ms": 0, "max_steps": 2}
    ).json()["session_id"]
    assert read_events(client, session_id)[-1][1]["task_id"] == public_id


def test_unknown_task_falls_back_to_the_default_demo_task(client) -> None:
    session_id = client.post(
        "/viewer/api/demo/start", json={"task_id": "bogus", "step_delay_ms": 0, "max_steps": 1}
    ).json()["session_id"]
    assert read_events(client, session_id)[-1][1]["task_id"] == "hard"
