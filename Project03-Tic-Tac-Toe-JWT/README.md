# Project 03 — Tic-Tac-Toe JWT API (Auth Rotation + Leaderboard)

A production-styled Flask REST API extending the multiplayer Tic-Tac-Toe backend with **JWT access/refresh token authentication**, **single-use refresh token rotation with JTI revocation**, **match history**, and **win-rate leaderboard ranking**, developed as part of the **School 21** software engineering curriculum.

## Security & Engineering Highlights

- **Single-use refresh token rotation**: Tracks revoked refresh token `jti` values in `revoked_tokens` (`RevokedTokenEntity`); reused tokens return `401 Unauthorized`.
- **Cross-user rotation protection**: `/auth/refresh` verifies the refresh token subject UUID matches the authenticated Bearer access token's `g.current_user_id`.
- **Single-pass JWT verification**: `UserAuthenticator` enforces strict `Bearer <token>` format and decodes each token once via `JwtProvider`.
- **True win-rate leaderboard**: Computes `wins / total_completed` strictly over users with `total_completed > 0`, ordered by win rate DESC, total wins DESC, login ASC; enforces `1 <= limit <= 100`.
- **Environment-driven secrets**: Reads `JWT_SECRET_KEY` and `DATABASE_URL` from environment variables (with explicit warning on dev fallback).

## Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `GET` | `/health` | No | Service health check |
| `POST` | `/auth/register` | No | Register a new user (`409` on duplicate) |
| `POST` | `/auth/login` | No | Issue access & refresh JWT pair |
| `POST` | `/auth/token` | No | Mint a new access token from a valid refresh token |
| `POST` | `/auth/refresh` | Bearer | Rotate access & refresh tokens (single-use) |
| `POST` | `/game` | Bearer | Create a game (PvAI or PvP) |
| `GET` | `/games` | Bearer | List open multiplayer games |
| `GET` | `/games/completed` | Bearer | List authenticated user's completed games |
| `GET` | `/leaderboard?n=10` | Bearer | Top players ranked by true win rate |
| `POST` | `/game/<game_id>/join` | Bearer | Join an open multiplayer game |
| `GET` | `/game/<game_id>` | Bearer | Retrieve game state |
| `POST` | `/game/<game_id>` | Bearer | Submit a move |

## Run & Test

```bash
docker compose up --build

# Local tests (SQLite in-memory)
pip install -r requirements.txt
pytest -q
```
