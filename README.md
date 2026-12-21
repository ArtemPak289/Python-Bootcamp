# Python Bootcamp Portfolio

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-D71F00)
![pytest](https://img.shields.io/badge/pytest-verified-0A9EDC?logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A curated portfolio of backend services, graph algorithms, and data engineering projects developed as part of the **School 21** software engineering curriculum. Each project has been hardened, documented, containerized (where applicable), and verified with automated tests.

## Projects Matrix

| # | Project | Domain & Architecture | Core Tech Stack | Highlights |
|---|---------|----------------------|-----------------|------------|
| 01 | [Project01-Tic-Tac-Toe-Web](./Project01-Tic-Tac-Toe-Web) | Layered REST API + DI | Python, Flask, Minimax AI, pytest | Alpha-beta pruning AI, `RLock` thread-safety, strict UUID normalization |
| 02 | [Project02-Tic-Tac-Toe-Multiplayer](./Project02-Tic-Tac-Toe-Multiplayer) | Stateful Multiplayer Backend | Flask, SQLAlchemy, PostgreSQL, Docker | HTTP Basic auth, `SELECT ... FOR UPDATE` row locking, `409` conflict handling |
| 03 | [Project03-Tic-Tac-Toe-JWT](./Project03-Tic-Tac-Toe-JWT) | JWT Auth + Leaderboard API | Flask-JWT-Extended, PyJWT, PostgreSQL, Docker | Single-use refresh token JTI revocation, cross-user protection, true win-rate leaderboard |
| 04 | [Project04-Simple-Navigator](./Project04-Simple-Navigator) | Graph Algorithms Library & CLI | Pure Python, pytest | DFS/BFS, Dijkstra, Floyd–Warshall, Prim MST, TSP (ACO, Held–Karp DP, Simulated Annealing) |
| 05 | [Project05-Pangolin-Weather-DWH](./Project05-Pangolin-Weather-DWH) | Data Warehouse & ETL Pipeline | PostgreSQL, PL/pgSQL, pandas, seaborn, matplotlib | Daily range partitioning, retention archiving, ANSI-SPARC views, JSONB audit triggers, headless dashboard |

## Directory Structure

```text
Python-Bootcamp/
├── Project01-Tic-Tac-Toe-Web/
├── Project02-Tic-Tac-Toe-Multiplayer/
├── Project03-Tic-Tac-Toe-JWT/
├── Project04-Simple-Navigator/
├── Project05-Pangolin-Weather-DWH/
├── LICENSE
├── Makefile
├── .gitignore
└── README.md
```

## Quickstart & Verification

Run every project's test suite from the repository root:

```bash
make test
```

Run an individual project's tests:

```bash
cd Project03-Tic-Tac-Toe-JWT && pytest -q
```

Start a containerized backend (Projects 02, 03, or 05):

```bash
cd Project03-Tic-Tac-Toe-JWT
docker compose up --build
```

## License

Licensed under the [MIT License](./LICENSE) © 2026 Artem Pak.
