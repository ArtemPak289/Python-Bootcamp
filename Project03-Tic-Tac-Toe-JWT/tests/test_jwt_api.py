from __future__ import annotations

import sys
from pathlib import Path

import pytest

_ROOT = str(Path(__file__).resolve().parent.parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from main import create_app  # noqa: E402


@pytest.fixture()
def client():
    app = create_app(
        database_uri="sqlite:///:memory:",
        jwt_secret_key="test-jwt-secret-key-at-least-32-bytes-long",
    )
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _register_and_login(client, login: str, password: str = "secret123") -> dict[str, str]:
    r_reg = client.post("/auth/register", json={"login": login, "password": password})
    assert r_reg.status_code == 201
    r_log = client.post("/auth/login", json={"login": login, "password": password})
    assert r_log.status_code == 200
    return r_log.get_json()


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_register_validation_and_conflict(client):
    assert client.post("/auth/register", json={"login": "bad:name", "password": "pw"}).status_code == 400
    assert client.post("/auth/register", json={"login": "x" * 129, "password": "pw"}).status_code == 400
    assert client.post("/auth/register", json={"login": "alice", "password": "pw"}).status_code == 201
    assert client.post("/auth/register", json={"login": "alice", "password": "pw"}).status_code == 409


def test_strict_bearer_prefix_and_refresh_security(client):
    alice = _register_and_login(client, "alice")
    bob = _register_and_login(client, "bob")

    # Wrong scheme / lowercase bearer rejected
    assert client.get("/games", headers={"Authorization": f"bearer {alice['accessToken']}"}).status_code == 401
    assert client.get("/games", headers={"Authorization": f"Basic {alice['accessToken']}"}).status_code == 401
    # Refresh token cannot be used as access token
    assert client.get("/games", headers=_bearer(alice["refreshToken"])).status_code == 401
    # Valid Bearer access token works
    assert client.get("/games", headers=_bearer(alice["accessToken"])).status_code == 200

    # Mint new access token via /auth/token
    r_tok = client.post("/auth/token", json={"refreshToken": alice["refreshToken"]})
    assert r_tok.status_code == 200
    assert r_tok.get_json()["accessToken"]

    # Cross-user refresh rotation must be rejected! (Bob tries to rotate Alice's refresh token)
    r_cross = client.post(
        "/auth/refresh",
        json={"refreshToken": alice["refreshToken"]},
        headers=_bearer(bob["accessToken"]),
    )
    assert r_cross.status_code == 401

    # Legitimate single-use refresh rotation succeeds once
    r_rot1 = client.post(
        "/auth/refresh",
        json={"refreshToken": alice["refreshToken"]},
        headers=_bearer(alice["accessToken"]),
    )
    assert r_rot1.status_code == 200
    new_tokens = r_rot1.get_json()
    assert new_tokens["refreshToken"] != alice["refreshToken"]

    # Reusing the revoked old refresh token must fail on BOTH /auth/refresh and /auth/token
    r_reuse1 = client.post(
        "/auth/refresh",
        json={"refreshToken": alice["refreshToken"]},
        headers=_bearer(new_tokens["accessToken"]),
    )
    assert r_reuse1.status_code == 401

    r_reuse2 = client.post("/auth/token", json={"refreshToken": alice["refreshToken"]})
    assert r_reuse2.status_code == 401

    # New refresh token works
    r_rot2 = client.post(
        "/auth/refresh",
        json={"refreshToken": new_tokens["refreshToken"]},
        headers=_bearer(new_tokens["accessToken"]),
    )
    assert r_rot2.status_code == 200


def test_create_game_json_validation(client):
    alice = _register_and_login(client, "alice")
    h = _bearer(alice["accessToken"])

    assert client.post("/game", headers=h).status_code == 201
    assert (
        client.post(
            "/game",
            data="{broken",
            content_type="application/json",
            headers=h,
        ).status_code
        == 400
    )
    assert client.post("/game", json=[1, 2, 3], headers=h).status_code == 400


def _play_pvp_game(client, h_x, h_o, outcome: str) -> str:
    game_id = client.post("/game", json={"vs_computer": False}, headers=h_x).get_json()["id"]
    assert client.post(f"/game/{game_id}/join", headers=h_o).status_code == 200

    if outcome == "x_wins":
        moves = [
            (h_x, [[1, 0, 0], [0, 0, 0], [0, 0, 0]]),
            (h_o, [[1, 0, 0], [2, 0, 0], [0, 0, 0]]),
            (h_x, [[1, 1, 0], [2, 0, 0], [0, 0, 0]]),
            (h_o, [[1, 1, 0], [2, 2, 0], [0, 0, 0]]),
            (h_x, [[1, 1, 1], [2, 2, 0], [0, 0, 0]]),
        ]
    else:  # draw
        moves = [
            (h_x, [[1, 0, 0], [0, 0, 0], [0, 0, 0]]),
            (h_o, [[1, 2, 0], [0, 0, 0], [0, 0, 0]]),
            (h_x, [[1, 2, 1], [0, 0, 0], [0, 0, 0]]),
            (h_o, [[1, 2, 1], [0, 2, 0], [0, 0, 0]]),
            (h_x, [[1, 2, 1], [1, 2, 0], [0, 0, 0]]),
            (h_o, [[1, 2, 1], [1, 2, 2], [0, 0, 0]]),
            (h_x, [[1, 2, 1], [1, 2, 2], [0, 1, 0]]),
            (h_o, [[1, 2, 1], [1, 2, 2], [2, 1, 0]]),
            (h_x, [[1, 2, 1], [1, 2, 2], [2, 1, 1]]),
        ]

    for headers, board in moves:
        r = client.post(f"/game/{game_id}", json={"board": board}, headers=headers)
        assert r.status_code == 200
    return game_id


def test_history_and_true_win_rate_leaderboard(client):
    alice = _register_and_login(client, "alice")
    bob = _register_and_login(client, "bob")
    charlie = _register_and_login(client, "charlie")  # 0 completed games -> excluded!

    h_a = _bearer(alice["accessToken"])
    h_b = _bearer(bob["accessToken"])
    h_c = _bearer(charlie["accessToken"])

    # Game 1: alice wins (1/1 vs bob 0/1)
    _play_pvp_game(client, h_a, h_b, "x_wins")
    # Game 2: draw (alice 1/2 = 0.5, bob 0/2 = 0.0)
    _play_pvp_game(client, h_a, h_b, "draw")

    # History endpoint
    hist = client.get("/games/completed", headers=h_a)
    assert hist.status_code == 200
    assert len(hist.get_json()) == 2

    # Leaderboard true win rate math: wins / total_completed
    lb = client.get("/leaderboard?n=10", headers=h_c)
    assert lb.status_code == 200
    entries = lb.get_json()
    assert len(entries) == 2  # charlie has 0 completed games so excluded
    assert entries[0]["login"] == "alice"
    assert entries[0]["win_ratio"] == pytest.approx(0.5)
    assert entries[1]["login"] == "bob"
    assert entries[1]["win_ratio"] == pytest.approx(0.0)

    # Validation bounds on ?n=
    assert client.get("/leaderboard?n=abc", headers=h_c).status_code == 400
    assert client.get("/leaderboard?n=0", headers=h_c).status_code == 400
    assert client.get("/leaderboard?n=-5", headers=h_c).status_code == 400
    assert client.get("/leaderboard?n=101", headers=h_c).status_code == 400
