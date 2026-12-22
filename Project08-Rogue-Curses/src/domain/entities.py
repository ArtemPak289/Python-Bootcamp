"""Game entities: rooms, corridors, items, backpack, hero, enemies, level."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict

from config import MAP_W, MAP_H, SLOT_LIMIT, START_HP, START_AGI, START_STR
from domain.enums import (
    Tile,
    PASSABLE,
    ItemKind,
    EnemyKind,
    ITEM_SYMBOL,
    ENEMY_SYMBOL,
    ENEMY_COLOR,
)


@dataclass
class Room:
    x: int
    y: int
    w: int
    h: int
    sect: int
    is_start: bool = False
    is_exit: bool = False
    seen: bool = False
    doors: list = field(default_factory=list)

    @property
    def x2(self) -> int:
        return self.x + self.w - 1

    @property
    def y2(self) -> int:
        return self.y + self.h - 1

    def cells(self):
        """Everything incl walls."""
        for yy in range(self.y, self.y2 + 1):
            for xx in range(self.x, self.x2 + 1):
                yield xx, yy

    def inner(self):
        """Floor only."""
        for yy in range(self.y + 1, self.y2):
            for xx in range(self.x + 1, self.x2):
                yield xx, yy

    def holds(self, x: int, y: int) -> bool:
        return self.x <= x <= self.x2 and self.y <= y <= self.y2

    def inside(self, x: int, y: int) -> bool:
        return self.x < x < self.x2 and self.y < y < self.y2

    def center(self):
        return self.x + self.w // 2, self.y + self.h // 2

    def random_inner(self, rng):
        return (rng.randint(self.x + 1, self.x2 - 1),
                rng.randint(self.y + 1, self.y2 - 1))

    def to_dict(self):
        d = asdict(self)
        d["doors"] = [list(p) for p in self.doors]
        return d

    @classmethod
    def from_dict(cls, d):
        r = cls(**{k: v for k, v in d.items() if k != "doors"})
        r.doors = [tuple(p) for p in d.get("doors", [])]
        return r


@dataclass
class Corridor:
    a: int                      # room idx
    b: int
    cells: list = field(default_factory=list)
    door_a: tuple = (0, 0)
    door_b: tuple = (0, 0)

    def to_dict(self):
        return {
            "a": self.a,
            "b": self.b,
            "cells": [list(c) for c in self.cells],
            "door_a": list(self.door_a),
            "door_b": list(self.door_b),
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            a=d["a"],
            b=d["b"],
            cells=[tuple(c) for c in d["cells"]],
            door_a=tuple(d["door_a"]),
            door_b=tuple(d["door_b"]),
        )


@dataclass
class Item:
    kind: str
    name: str
    x: int = -1
    y: int = -1
    subtype: str = ""        # which stat it boosts / key color / weapon class
    health: int = 0          # food heal amount
    max_health: int = 0
    agility: int = 0
    strength: int = 0
    cost: int = 0            # treasure value
    duration: int = 0        # elixir turns

    @property
    def symbol(self) -> str:
        return ITEM_SYMBOL[ItemKind(self.kind)]

    def label(self) -> str:
        if self.kind == ItemKind.FOOD:
            return f"{self.name} (+{self.health} hp)"
        if self.kind == ItemKind.WEAPON:
            return f"{self.name} (+{self.strength} str)"
        if self.kind == ItemKind.KEY:
            return f"{self.subtype} key"
        bonus = []
        for st in ("max_health", "agility", "strength"):
            v = getattr(self, st)
            if v:
                bonus.append(f"+{v} {st.replace('_', ' ')}")
        tail = ", ".join(bonus)
        if self.kind == ItemKind.ELIXIR:
            tail += f" for {self.duration} turns"
        return f"{self.name} ({tail})"

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


@dataclass
class Effect:
    """Temp elixir buff."""

    stat: str
    amount: int
    turns: int
    name: str = ""

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


class Backpack:
    """9 slots per type, treasure stacks in one cell."""

    TYPES = (ItemKind.WEAPON, ItemKind.FOOD, ItemKind.ELIXIR, ItemKind.SCROLL)

    def __init__(self):
        self.slots = {t.value: [] for t in self.TYPES}
        self.treasure = 0
        self.keys = []

    def add(self, item: Item) -> bool:
        if item.kind == ItemKind.TREASURE:
            self.treasure += item.cost
            return True
        if item.kind == ItemKind.KEY:
            if item.subtype not in self.keys:
                self.keys.append(item.subtype)
            return True
        box = self.slots.get(item.kind)
        if box is None or len(box) >= SLOT_LIMIT:
            return False
        box.append(item)
        return True

    def items(self, kind) -> list:
        return self.slots.get(str(kind.value if hasattr(kind, "value") else kind), [])

    def take(self, kind, idx):
        box = self.items(kind)
        if 0 <= idx < len(box):
            return box.pop(idx)
        return None

    def to_dict(self):
        return {
            "slots": {k: [i.to_dict() for i in v] for k, v in self.slots.items()},
            "treasure": self.treasure,
            "keys": list(self.keys),
        }

    @classmethod
    def from_dict(cls, d):
        b = cls()
        for k, v in d.get("slots", {}).items():
            b.slots[k] = [Item.from_dict(i) for i in v]
        b.treasure = d.get("treasure", 0)
        b.keys = list(d.get("keys", []))
        return b


@dataclass
class Character:
    x: int = 0
    y: int = 0
    max_health: int = START_HP
    health: int = START_HP
    agility: int = START_AGI
    strength: int = START_STR
    weapon: Item = None
    sleep: int = 0
    facing: int = 0          # 0..7, used by the 3d view
    backpack: Backpack = field(default_factory=Backpack)
    effects: list = field(default_factory=list)

    @property
    def alive(self) -> bool:
        return self.health > 0

    @property
    def gold(self) -> int:
        return self.backpack.treasure

    def heal(self, amount: int) -> int:
        before = self.health
        self.health = min(self.max_health, self.health + amount)
        return self.health - before

    def to_dict(self):
        return {
            "x": self.x,
            "y": self.y,
            "max_health": self.max_health,
            "health": self.health,
            "agility": self.agility,
            "strength": self.strength,
            "weapon": self.weapon.to_dict() if self.weapon else None,
            "sleep": self.sleep,
            "facing": self.facing,
            "backpack": self.backpack.to_dict(),
            "effects": [e.to_dict() for e in self.effects],
        }

    @classmethod
    def from_dict(cls, d):
        c = cls(
            x=d["x"], y=d["y"],
            max_health=d["max_health"], health=d["health"],
            agility=d["agility"], strength=d["strength"],
            sleep=d.get("sleep", 0), facing=d.get("facing", 0),
        )
        c.weapon = Item.from_dict(d["weapon"]) if d.get("weapon") else None
        c.backpack = Backpack.from_dict(d.get("backpack", {}))
        c.effects = [Effect.from_dict(e) for e in d.get("effects", [])]
        return c


@dataclass
class Enemy:
    kind: str
    x: int = 0
    y: int = 0
    max_health: int = 10
    health: int = 10
    agility: int = 5
    strength: int = 5
    hostility: int = 4
    room: int = -1
    chasing: bool = False
    invisible: bool = False
    rest: int = 0            # ogre skips a turn after hitting
    first_miss: bool = False  # vampire freebie already spent
    revealed: bool = True    # mimic disguise
    dx: int = 1              # snake diagonal dir
    dy: int = 1
    disguise: str = "%"
    gold: int = 0

    @property
    def alive(self) -> bool:
        return self.health > 0

    @property
    def symbol(self) -> str:
        if self.kind == EnemyKind.MIMIC and not self.revealed:
            return self.disguise
        return ENEMY_SYMBOL[EnemyKind(self.kind)]

    @property
    def color(self) -> str:
        if self.kind == EnemyKind.MIMIC and not self.revealed:
            return "yellow"
        return ENEMY_COLOR[EnemyKind(self.kind)]

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


class Level:
    def __init__(self, index: int):
        self.index = index
        self.grid = [[Tile.EMPTY] * MAP_W for _ in range(MAP_H)]
        self.explored = [[False] * MAP_W for _ in range(MAP_H)]
        self.rooms: list = []
        self.corridors: list = []
        self.items: list = []
        self.enemies: list = []
        self.exit_pos = (0, 0)
        self.start_room = 0
        self.locks: dict = {}    # (x, y) -> color

    # --- map queries ---
    def tile(self, x, y):
        if 0 <= x < MAP_W and 0 <= y < MAP_H:
            return self.grid[y][x]
        return Tile.EMPTY

    def set_tile(self, x, y, t):
        if 0 <= x < MAP_W and 0 <= y < MAP_H:
            self.grid[y][x] = t

    def walkable(self, x, y) -> bool:
        return self.tile(x, y) in PASSABLE

    def room_at(self, x, y):
        for r in self.rooms:
            if r.holds(x, y):
                return r
        return None

    def room_index_at(self, x, y):
        for i, r in enumerate(self.rooms):
            if r.holds(x, y):
                return i
        return -1

    def enemy_at(self, x, y):
        for e in self.enemies:
            if e.alive and e.x == x and e.y == y:
                return e
        return None

    def item_at(self, x, y):
        for it in self.items:
            if it.x == x and it.y == y:
                return it
        return None

    def to_dict(self):
        return {
            "index": self.index,
            "grid": ["".join(str(c) for c in row) for row in self.grid],
            "explored": ["".join("1" if c else "0" for c in row) for row in self.explored],
            "rooms": [r.to_dict() for r in self.rooms],
            "corridors": [c.to_dict() for c in self.corridors],
            "items": [i.to_dict() for i in self.items],
            "enemies": [e.to_dict() for e in self.enemies],
            "exit_pos": list(self.exit_pos),
            "start_room": self.start_room,
            "locks": {f"{x},{y}": c for (x, y), c in self.locks.items()},
        }

    @classmethod
    def from_dict(cls, d):
        lvl = cls(d["index"])
        lvl.grid = [[int(ch) for ch in row] for row in d["grid"]]
        lvl.explored = [[ch == "1" for ch in row] for row in d["explored"]]
        lvl.rooms = [Room.from_dict(r) for r in d["rooms"]]
        lvl.corridors = [Corridor.from_dict(c) for c in d["corridors"]]
        lvl.items = [Item.from_dict(i) for i in d["items"]]
        lvl.enemies = [Enemy.from_dict(e) for e in d["enemies"]]
        lvl.exit_pos = tuple(d["exit_pos"])
        lvl.start_room = d["start_room"]
        lvl.locks = {}
        for key, color in d.get("locks", {}).items():
            sx, sy = key.split(",")
            lvl.locks[(int(sx), int(sy))] = color
        return lvl
