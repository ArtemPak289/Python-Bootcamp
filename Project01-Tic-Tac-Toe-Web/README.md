# Project 01 — Tic-Tac-Toe Web API (Minimax AI)

A layered Flask REST API for single-player Tic-Tac-Toe against an unbeatable **Minimax AI** with alpha-beta pruning, developed as part of the **School 21** software engineering curriculum.

## Architecture

Follows clean layered architecture with explicit dependency injection (`di/container.py`):

- **`domain/`**: Pure game models (`Game`, `GameBoard`), `GameServiceInterface`, and `GameService` (Minimax + alpha-beta pruning + thread-safe `RLock`).
- **`datasource/`**: Thread-safe in-memory `GameStorage`, `GameEntity`, repository interface/implementation, and domain↔entity mappers.
- **`web/`**: Flask blueprint (`game_routes.py`), `GameController`, DTOs (`GameDTO`, `GameBoardDTO`), and domain↔DTO mappers.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Service health check (`{"status": "ok"}`) |
| `POST` | `/game/<game_id>` | Submit player move (`1`) and receive Minimax AI response (`2`) |

### Cell Encoding
- `0` — Empty
- `1` — Player
- `2` — Computer (AI)

### Example Request
```bash
curl -X POST http://localhost:5000/game/123e4567-e89b-12d3-a456-426614174000 \
  -H "Content-Type: application/json" \
  -d '{"board": [[1, 0, 0], [0, 0, 0], [0, 0, 0]]}'
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Server bind host |
| `PORT` | `5000` | Server bind port |

## Run & Test

```bash
pip install -r requirements.txt
python main.py
pytest -q
```
