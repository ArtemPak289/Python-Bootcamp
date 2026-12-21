from __future__ import annotations

import base64
import sys
from pathlib import Path

import pytest

_ROOT = str(Path(__file__).resolve().parent.parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from main import create_app  # noqa: E402


def _basic(login: str, password: str) -> dict[str, str]:
    token = base64.b64encode(f"{login}:{password}".encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {token}"}


@pytest.fixture()
def client():
    app = create_app(database_uri="sqlite:///:memory:")
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _register(client, login: str, password: str = "secret123"):
    return client.post("/auth/register", json={"login": login, "password": password})


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_registration_validation_and_conflict(client):
    # Colon rejected
    assert _register(client, "bad:user").status_code == 400
    # Over 128 chars rejected
    assert _register(client, "a" * 129).status_code == 400
    # Empty login rejected
    assert _register(client, "   ").status_code == 400

    # Valid registration succeeds
    assert _register(client, "alice").status_code == 201
    # Duplicate registration returns 409 Conflict
    dup = _register(client, "alice")
    assert dup.status_code == 409


def test_basic_auth_enforcement_and_www_authenticate(client):
    _register(client, "alice", "pass1")

    # Missing header
    r1 = client.get("/games")
    assert r1.status_code == 401
    assert "Basic" in r1.headers.get("WWW-Authenticate", "")

    # Raw base64 without 'Basic ' prefix must be rejected
    raw_token = base64.b64encode(b"alice:pass1").decode("ascii")
    r2 = client.get("/games", headers={"Authorization": raw_token})
    assert r2.status_code == 401
    assert "Basic" in r2.headers.get("WWW-Authenticate", "")

    # Login endpoint 401 also includes WWW-Authenticate
    r3 = client.post("/auth/login", headers=_basic("alice", "wrong"))
    assert r3.status_code == 401
    assert "Basic" in r3.headers.get("WWW-Authenticate", "")

    # Valid login succeeds
    r4 = client.post("/auth/login", headers=_basic("alice", "pass1"))
    assert r4.status_code == 200
    assert "id" in r4.get_json()


def test_create_game_json_validation(client):
    _register(client, "alice", "pw")
    headers = _basic("alice", "pw")

    # Empty body allowed as default {}
    r_empty = client.post("/game", headers=headers)
    assert r_empty.status_code == 201
    assert r_empty.get_json()["is_vs_computer"] is True

    # Malformed JSON rejected with 400
    r_malformed = client.post(
        "/game",
        data="{not valid json",
        content_type="application/json",
        headers=headers,
    )
    assert r_malformed.status_code == 400

    # Non-dict JSON rejected with 400
    r_list = client.post("/game", json=["nope"], headers=headers)
    assert r_list.status_code == 400


def test_multiplayer_full_game_victory(client):
    _register(client, "alice", "pw")
    _register(client, "bob", "pw")
    h_alice = _basic("alice", "pw")
    h_bob = _basic("bob", "pw")

    alice_id = client.post("/auth/login", headers=h_alice).get_json()["id"]

    # Alice creates PvP game
    create_resp = client.post("/game", json={"vs_computer": False}, headers=h_alice)
    assert create_resp.status_code == 201
    game_id = create_resp.get_json()["id"]
    assert create_resp.get_json()["state"] == "waiting_for_players"

    # Alice cannot join her own game
    assert client.post(f"/game/{game_id}/join", headers=h_alice).status_code == 400

    # Bob sees it in /games and joins
    open_games = client.get("/games", headers=h_bob).get_json()
    assert any(g["id"] == game_id for g in open_games)

    join_resp = client.post(f"/game/{game_id}/join", headers=h_bob)
    assert join_resp.status_code == 200
    assert join_resp.get_json()["state"] == "player_turn"

    # Bob tries to play out of turn -> 403
    b = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    b_bad = [[2, 0, 0], [0, 0, 0], [0, 0, 0]]
    assert client.post(f"/game/{game_id}", json={"board": b_bad}, headers=h_bob).status_code == 403

    # Alice wins across top row
    moves = [
        (h_alice, [[1, 0, 0], [0, 0, 0], [0, 0, 0]]),
        (h_bob, [[1, 0, 0], [2, 0, 0], [0, 0, 0]]),
        (h_alice, [[1, 1, 0], [2, 0, 0], [0, 0, 0]]),
        (h_bob, [[1, 1, 0], [2, 2, 0], [0, 0, 0]]),
        (h_alice, [[1, 1, 1], [2, 2, 0], [0, 0, 0]]),
    ]
    last_resp = None
    for headers, board in moves:
        last_resp = client.post(f"/game/{game_id}", json={"board": board}, headers=headers)
        assert last_resp.status_code == 200

    result = last_resp.get_json()
    assert result["state"] == "victory"
    assert result["winner_id"] == alice_id
    assert b  # silence unused lint


def test_vs_computer_ai_responds(client):
    _register(client, "alice", "pw")
    headers = _basic("alice", "pw")
    game_id = client.post("/game", json={"vs_computer": True}, headers=headers).get_json()["id"]

    resp = client.post(
        f"/game/{game_id}",
        json={"board": [[1, 0, 0], [0, 0, 0], [0, 0, 0]]},
        headers=headers,
    )
    assert resp.status_code == 200
    board = resp.get_json()["board"]
    assert board[1][1] == 2
