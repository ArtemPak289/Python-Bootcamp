# Project 08 — Rogue Curses (2D & 3D Raycasting Roguelike)

A console-based roguelike inspired by **Rogue (1980)** built with Python's `curses` library, clean three-layer architecture (Domain, Data, Presentation), procedural 3×3 room-and-corridor generation, Bresenham fog of war, DOOM-style colored keys and doors, dynamic difficulty balancing, and a live first-person **3D raycasting** mode with a 2D minimap.

> **Team Project:** Developed collaboratively as a team project as part of the **School 21** software engineering curriculum.

## Key Features

- **Clean Architecture & Dependency Inversion**: Pure `domain/` layer has zero dependencies on `curses` or filesystem I/O, interacting with persistence solely via `Protocol` interfaces (`domain/ports.py`).
- **Procedural 21-Floor Dungeon**: 3×3 section room generator with spanning-tree corridors + extra loops, BFS connectivity validation, and softlock-free colored key/door placement.
- **6 Distinct Enemy Archetypes**: Zombie, Vampire (first-strike dodge + max-HP drain), Ghost (teleport + invisibility), Ogre (2-tile movement + rest & guaranteed counterattack), Snake Mage (diagonal patrol + sleep effect), and Mimic (item disguise).
- **Dynamic Auto-Difficulty**: Sliding-window balance controller (`domain/balance.py`) adapts enemy counts, enemy strength, and healing supply based on recent HP loss.
- **Dual 2D & 3D Raycasting Views**: Toggle seamlessly (`v`) between classic top-down 2D fog-of-war view and textured first-person 3D raycasting with a corner 2D minimap.
- **Atomic JSON Persistence**: Auto-saves on level transition and menu exit via atomic temp-file replacement (`os.replace`), plus persistent treasure-sorted leaderboard.

## Architecture

```text
Project08-Rogue-Curses/
├── src/
│   ├── main.py              # CLI entry point (curses.wrapper)
│   ├── config.py            # Grid geometry, player stats, and storage constants
│   ├── domain/              # Pure framework-free game engine
│   │   ├── entities.py      # Room, Corridor, Item, Backpack, Character, Enemy, Level
│   │   ├── enums.py         # Tile codes, item/enemy kinds, key colors
│   │   ├── factory.py       # Depth-scaled enemy and item factories
│   │   ├── generator.py     # 3x3 procedural dungeon + BFS connectivity & key validator
│   │   ├── vision.py        # Bresenham line-of-sight & fog of war
│   │   ├── combat.py        # Turn-based hit roll, damage calculation, special effects
│   │   ├── ai.py            # Idle room patterns & BFS shortest-path chasing
│   │   ├── balance.py       # Adaptive difficulty tuning
│   │   ├── stats.py         # Run telemetry & leaderboard schema
│   │   ├── ports.py         # SaveRepo & StatsRepo protocols
│   │   └── game.py          # Turn-based Game session coordinator
│   ├── datalayer/
│   │   └── repository.py    # Atomic JSON SaveRepository & StatsRepository
│   ├── presentation/
│   │   ├── app.py           # Curses event loop & input controller
│   │   ├── render2d.py      # Top-down 2D renderer with fog of war
│   │   ├── render3d.py      # First-person raycasting renderer + 2D minimap
│   │   ├── screens.py       # Menus, inventory picker, leaderboard, help
│   │   └── colors.py        # Curses color pair setup
│   └── data/
│       └── stats.json       # Leaderboard storage (initial empty state)
├── tests/
│   └── test_rogue_domain.py # Headless pytest suite for domain & datalayer
├── requirements.txt
└── README.md
```

## Controls

| Key | Action |
|-----|--------|
| `w a s d` / Arrow keys | Move / bump enemy to attack (in 3D: `w`/`s` move, `a`/`d` turn) |
| `h` | Equip weapon (`0` to stow back in backpack) |
| `j` / `k` / `e` | Use food / drink elixir / read scroll |
| `i` / `v` / `?` / `q` | Backpack / toggle 2D–3D view / help / save & return to menu |

## How to Run

Requires a terminal of at least **78×23** characters (on Windows, install `windows-curses`).

```bash
pip install -r requirements.txt
python3 src/main.py
```

## How to Test

All domain, procedural generation, AI, combat, vision, balance, and persistence tests run completely headless (no TTY required):

```bash
pytest -q
```
