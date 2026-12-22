from __future__ import annotations

import random
import sys
from pathlib import Path

import pytest

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from config import MAX_LEVEL, SLOT_LIMIT  # noqa: E402
from datalayer.repository import SaveRepository, StatsRepository  # noqa: E402
from domain import ai, combat, factory  # noqa: E402
from domain.balance import Balance  # noqa: E402
from domain.entities import Backpack, Character, Effect, Enemy, Item, Level  # noqa: E402
from domain.enums import EnemyKind, ItemKind, Stat, Tile  # noqa: E402
from domain.game import Game  # noqa: E402
from domain.generator import Generator  # noqa: E402
from domain.vision import bresenham, line_of_sight, visible_cells  # noqa: E402


def test_generator_connectivity_and_no_softlock():
    for seed in range(1, 15):
        rng = random.Random(seed * 31)
        gen = Generator(rng)
        level_num = (seed % 10) + 1
        lvl = gen.generate(level_num)

        assert len(lvl.rooms) == 9
        assert lvl.tile(*lvl.exit_pos) == Tile.EXIT
        # All 9 rooms must be physically connected (with all keys unlocked)
        start = lvl.rooms[lvl.start_room].center()
        seen_all = gen._flood(lvl, start, keys=set(lvl.locks.values()))
        assert all(any(c in seen_all for c in r.inner()) for r in lvl.rooms)
        assert gen._no_softlock(lvl) is True

        # Starting room must have no enemies
        start_room = lvl.rooms[lvl.start_room]
        for enemy in lvl.enemies:
            assert not start_room.holds(enemy.x, enemy.y)


def test_backpack_limits_and_stacking():
    bp = Backpack()
    rng = random.Random(1)
    for i in range(SLOT_LIMIT):
        assert bp.add(factory.make_food(rng)) is True
    assert bp.add(factory.make_food(rng)) is False  # Slot limit = 9

    assert bp.add(factory.make_treasure(rng, 25)) is True
    assert bp.add(factory.make_treasure(rng, 40)) is True
    assert bp.treasure == 65

    assert bp.add(factory.make_key("red")) is True
    assert bp.add(factory.make_key("red")) is True
    assert bp.keys == ["red"]


def test_combat_vampire_first_miss_and_ogre_counterattack():
    game = Game()
    game.new_game(seed=100)
    game.player.agility = 100  # Maximize hit probability

    vamp = factory.make_enemy(random.Random(1), EnemyKind.VAMPIRE, 1)
    hp_before = vamp.health
    msgs = combat.player_attacks(game, vamp)
    assert vamp.first_miss is True
    assert vamp.health == hp_before
    assert any("first strike" in m for m in msgs)

    # Second strike can land
    game.rng = random.Random(1)
    combat.player_attacks(game, vamp)
    assert vamp.health < hp_before

    # Resting ogre deals a guaranteed counterattack when struck
    ogre = factory.make_enemy(random.Random(2), EnemyKind.OGRE, 1)
    ogre.health = 500
    ogre.rest = 1
    player_hp_before = game.player.health
    msgs2 = combat.player_attacks(game, ogre)
    assert any("counterattacks" in m for m in msgs2)
    assert game.player.health < player_hp_before


def test_vision_bresenham_and_room_visibility():
    line = bresenham(0, 0, 4, 2)
    assert line[0] == (0, 0)
    assert line[-1] == (4, 2)
    assert len(line) == 5

    game = Game()
    game.new_game(seed=42)
    start_room = game.level.rooms[game.level.start_room]
    vis = visible_cells(game.level, game.player.x, game.player.y)
    assert start_room.seen is True
    for cell in start_room.inner():
        assert cell in vis
        assert game.level.explored[cell[1]][cell[0]] is True

    # Wall blocks line of sight to cells strictly behind it
    lvl = Level(1)
    for x in range(1, 6):
        lvl.set_tile(x, 3, Tile.FLOOR)
    lvl.set_tile(3, 3, Tile.WALL_V)
    assert line_of_sight(lvl, 1, 3, 5, 3) is False
    assert line_of_sight(lvl, 1, 3, 2, 3) is True


def test_ai_bfs_path_and_mimic_reveal():
    game = Game()
    game.new_game(seed=77)
    lvl = game.level
    room = lvl.rooms[lvl.start_room]
    lvl.enemies.clear()

    # Place player and mimic adjacent inside starting room
    px, py = room.x + 1, room.y + 1
    mx, my = room.x + 2, room.y + 1
    game.player.x, game.player.y = px, py
    mimic = Enemy(
        kind=EnemyKind.MIMIC.value,
        x=mx,
        y=my,
        max_health=20,
        health=20,
        agility=10,
        strength=4,
        hostility=2,
        room=lvl.start_room,
        revealed=False,
    )
    lvl.enemies.append(mimic)
    assert mimic.symbol == mimic.disguise

    ai.take_turn(mimic, game)
    assert mimic.revealed is True
    assert mimic.symbol == "m"

    # BFS shortest path between two floor cells in the same room
    path = ai.bfs_path(lvl, (room.x + 1, room.y + 1), (room.x + 3, room.y + 1))
    assert path == [(room.x + 2, room.y + 1), (room.x + 3, room.y + 1)]


def test_balance_adaptive_tuning():
    bal = Balance()
    p = Character(max_health=100, health=100)

    # Cruising with zero HP loss -> crank up difficulty
    for _ in range(3):
        bal.start_level(p)
        bal.end_level(p, food_used=0)
    hard = bal.tuning(4)
    assert hard["enemies"] > 1.0 and hard["items"] < 1.0

    # Heavy HP loss -> ease difficulty and boost healing
    bal_hard = Balance()
    for _ in range(3):
        p.health = 100
        bal_hard.start_level(p)
        p.health = 20
        bal_hard.end_level(p, food_used=2)
    easy = bal_hard.tuning(4)
    assert easy["enemies"] < 1.0 and easy["heal"] > 1.0


def test_elixir_expiration_never_kills_player():
    game = Game()
    game.new_game(seed=55)
    game.level.enemies.clear()

    elixir = Item(
        kind=ItemKind.ELIXIR.value,
        name="elixir of life",
        subtype=Stat.MAX_HEALTH.value,
        max_health=20,
        duration=2,
    )
    game.player.backpack.add(elixir)
    assert game.use_elixir(1) is True  # Consumes 1 turn during _world_turn
    assert len(game.player.effects) == 1
    # Drop player HP below elixir bonus before expiration
    game.player.health = 5
    game._tick_effects()
    assert game.player.health == 1
    assert game.player.alive is True


def test_level_transition_clears_keys_and_win_condition(tmp_path: Path):
    save_repo = SaveRepository(tmp_path / "nested" / "save.json")
    stats_repo = StatsRepository(tmp_path / "nested" / "stats.json")
    game = Game(save_repo=save_repo, stats_repo=stats_repo)
    game.new_game(seed=99)

    game.player.backpack.add(factory.make_key("red"))
    assert "red" in game.player.backpack.keys

    game._next_level()
    assert game.level_index == 2
    assert game.player.backpack.keys == []  # Keys must not leak across floors
    assert save_repo.exists() is True

    # Round-trip save & load
    saved = save_repo.load()
    restored = Game(save_repo=save_repo, stats_repo=stats_repo)
    assert restored.load(saved) is True
    assert restored.level_index == 2
    assert restored.player.x == game.player.x
    assert restored.load("not-a-dict") is False

    # Completing MAX_LEVEL wins the game, records stats, and clears save
    restored.level_index = MAX_LEVEL
    restored._next_level()
    assert restored.over is True
    assert restored.won is True
    assert save_repo.exists() is False
    top = stats_repo.top()
    assert len(top) == 1
    assert top[0]["result"] == "win"
    assert top[0]["level"] == MAX_LEVEL

    # Actions after game over must be ignored
    assert restored.use_food(1) is False
    assert len(stats_repo.top()) == 1
