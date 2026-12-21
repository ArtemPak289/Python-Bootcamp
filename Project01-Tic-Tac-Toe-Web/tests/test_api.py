from __future__ import annotations

import sys
import threading
import uuid
from pathlib import Path

import pytest

_ROOT = str(Path(__file__).resolve().parent.parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from domain.model.game_board import COMPUTER, EMPTY, PLAYER  # noqa: E402
from main import create_app  # noqa: E402


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _make_move(board: list[list[int]], row: int, col: int, mark: int = PLAYER) -> list[list[int]]:
    copy = [r[:] for r in board]
    copy[row][col] = mark
    return copy


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_first_move_and_ai_response(client):
    game_id = str(uuid.uuid4())
    board = [
        [PLAYER, EMPTY, EMPTY],
        [EMPTY, EMPTY, EMPTY],
        [EMPTY, EMPTY, EMPTY],
    ]
    resp = client.post(f"/game/{game_id}", json={"id": game_id, "board": board})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["id"] == game_id
    assert data["game_over"] is False
    assert data["winner"] is None

    updated = data["board"]
    ai_cells = sum(1 for r in updated for c in r if c == COMPUTER)
    assert ai_cells == 1
    # Optimal response to corner opening is the center cell
    assert updated[1][1] == COMPUTER


def test_uuid_normalization_matches_case_and_braces(client):
    raw_uuid = uuid.uuid4()
    url_id = str(raw_uuid).lower()
    body_id = "{" + str(raw_uuid).upper() + "}"
    board = [
        [EMPTY, EMPTY, EMPTY],
        [EMPTY, PLAYER, EMPTY],
        [EMPTY, EMPTY, EMPTY],
    ]
    resp = client.post(f"/game/{url_id}", json={"id": body_id, "board": board})
    assert resp.status_code == 200
    assert resp.get_json()["id"] == str(raw_uuid)


def test_invalid_uuid_and_mismatch_return_400(client):
    board = [[PLAYER, 0, 0], [0, 0, 0], [0, 0, 0]]
    assert client.post("/game/not-a-uuid", json={"board": board}).status_code == 400

    url_id = str(uuid.uuid4())
    other_id = str(uuid.uuid4())
    resp = client.post(f"/game/{url_id}", json={"id": other_id, "board": board})
    assert resp.status_code == 400
    assert "does not match" in resp.get_json()["error"].lower()


def test_board_validation_errors(client):
    game_id = str(uuid.uuid4())

    # Missing JSON body
    assert client.post(f"/game/{game_id}").status_code == 400
    # Missing board field
    assert client.post(f"/game/{game_id}", json={"id": game_id}).status_code == 400
    # Non-dict JSON
    assert client.post(f"/game/{game_id}", json=[1, 2, 3]).status_code == 400
    # Wrong dimensions
    assert client.post(f"/game/{game_id}", json={"board": [[1, 0], [0, 0]]}).status_code == 400
    # Invalid cell value (bool / out of range)
    assert client.post(f"/game/{game_id}", json={"board": [[True, 0, 0], [0, 0, 0], [0, 0, 0]]}).status_code == 400
    assert client.post(f"/game/{game_id}", json={"board": [[9, 0, 0], [0, 0, 0], [0, 0, 0]]}).status_code == 400
    # Zero moves
    assert client.post(f"/game/{game_id}", json={"board": [[0, 0, 0], [0, 0, 0], [0, 0, 0]]}).status_code == 400
    # Two player moves at once
    assert client.post(f"/game/{game_id}", json={"board": [[1, 1, 0], [0, 0, 0], [0, 0, 0]]}).status_code == 400
    # Player tries to place computer mark
    assert client.post(f"/game/{game_id}", json={"board": [[2, 0, 0], [0, 0, 0], [0, 0, 0]]}).status_code == 400


def test_altering_previous_move_and_playing_after_game_over(client):
    game_id = str(uuid.uuid4())
    board = [
        [PLAYER, EMPTY, EMPTY],
        [EMPTY, EMPTY, EMPTY],
        [EMPTY, EMPTY, EMPTY],
    ]
    r1 = client.post(f"/game/{game_id}", json={"board": board})
    assert r1.status_code == 200
    state1 = r1.get_json()["board"]

    # Attempt to erase player's previous move
    tampered = _make_move(state1, 0, 0, EMPTY)
    tampered = _make_move(tampered, 0, 1, PLAYER)
    r_bad = client.post(f"/game/{game_id}", json={"board": tampered})
    assert r_bad.status_code == 400
    assert "altered" in r_bad.get_json()["error"].lower()

    # Play until game over (pick first empty cell each turn)
    current = state1
    game_over = False
    for _ in range(8):
        empty_pos = next(
            (r, c) for r in range(3) for c in range(3) if current[r][c] == EMPTY
        )
        next_board = _make_move(current, empty_pos[0], empty_pos[1], PLAYER)
        resp = client.post(f"/game/{game_id}", json={"board": next_board})
        assert resp.status_code == 200
        payload = resp.get_json()
        current = payload["board"]
        if payload["game_over"]:
            game_over = True
            # Minimax AI should never lose
            assert payload["winner"] in (None, COMPUTER)
            break
    assert game_over is True

    # Further moves after game over must be rejected
    empty_cells = [(r, c) for r in range(3) for c in range(3) if current[r][c] == EMPTY]
    if empty_cells:
        r, c = empty_cells[0]
        r_after = client.post(f"/game/{game_id}", json={"board": _make_move(current, r, c, PLAYER)})
        assert r_after.status_code == 400
        assert "already over" in r_after.get_json()["error"].lower()


def test_minimax_blocks_immediate_win(client):
    game_id = str(uuid.uuid4())
    # Create valid sequence: turn 1 -> turn 2 where player threatens a win
    b1 = [
        [PLAYER, EMPTY, EMPTY],
        [EMPTY, EMPTY, EMPTY],
        [EMPTY, EMPTY, EMPTY],
    ]
    r1 = client.post(f"/game/{game_id}", json={"board": b1})
    assert r1.status_code == 200
    state1 = r1.get_json()["board"]
    # AI took center (1, 1); player plays (0, 1), threatening (0, 2)
    b2 = _make_move(state1, 0, 1, PLAYER)
    r2 = client.post(f"/game/{game_id}", json={"board": b2})
    assert r2.status_code == 200
    assert r2.get_json()["board"][0][2] == COMPUTER


def test_concurrent_same_turn_allows_only_one_success():
    app = create_app()
    app.config["TESTING"] = True
    game_id = str(uuid.uuid4())
    board = [
        [PLAYER, EMPTY, EMPTY],
        [EMPTY, EMPTY, EMPTY],
        [EMPTY, EMPTY, EMPTY],
    ]
    statuses: list[int] = []
    lock = threading.Lock()
    barrier = threading.Barrier(5)

    def send_move():
        with app.test_client() as c:
            barrier.wait()
            resp = c.post(f"/game/{game_id}", json={"board": board})
            with lock:
                statuses.append(resp.status_code)

    threads = [threading.Thread(target=send_move) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Exactly one thread should succeed; the rest see the updated state and get 400
    assert statuses.count(200) == 1
    assert statuses.count(400) == 4
