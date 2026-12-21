# Project 02 — Tic-Tac-Toe Multiplayer API (Basic Auth + PostgreSQL)

A multi-player Tic-Tac-Toe REST API with **HTTP Basic Authentication**, **SQLAlchemy persistence** (PostgreSQL in production, SQLite for tests), row-level locking (`SELECT ... FOR UPDATE`), and an unbeatable **Minimax AI** mode, developed as part of the **School 21** software engineering curriculum.

## Features

- User registration & login with hashed passwords (Werkzeug PBKDF2/scrypt) and strict `login` validation (1–128 chars, no `:` delimiter).
- Strict `Basic <base64>` header enforcement with `WWW-Authenticate: Basic realm="Tic-Tac-Toe"` on all `401` responses.
- Conflict-safe registration (`409 Conflict` with rollback on `IntegrityError`).
- Two game modes: Player vs. Minimax AI (`vs_computer: true`) and Player vs. Player (`vs_computer: false`).
- Row-level locking on `join_game` and `make_move` via `with_for_update()`.

## Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `GET` | `/health` | No | Service health check |
| `POST` | `/auth/register` | No | Register a new user |
| `POST` | `/auth/login` | Basic | Verify credentials and return user UUID |
| `POST` | `/game` | Basic | Create a game (`{"vs_computer": true/false}` or empty body) |
| `GET` | `/games` | Basic | List open multiplayer games waiting for players |
| `POST` | `/game/<game_id>/join` | Basic | Join an open multiplayer game |
| `GET` | `/game/<game_id>` | Basic | Retrieve current game state |
| `POST` | `/game/<game_id>` | Basic | Submit a move |
| `GET` | `/user/<user_id>` | Basic | Fetch user profile |

## Run & Test

```bash
# With Docker Compose (PostgreSQL 16 + Flask API)
docker compose up --build

# Local unit & integration tests (SQLite in-memory)
pip install -r requirements.txt
pytest -q
```
