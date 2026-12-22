"""Tile codes + item/enemy kinds."""

from enum import Enum


class Tile:
    """Plain ints so the grid dumps to json as is."""

    EMPTY = 0
    FLOOR = 1
    WALL_H = 2
    WALL_V = 3
    CORRIDOR = 4
    DOOR = 5
    EXIT = 6


PASSABLE = (Tile.FLOOR, Tile.CORRIDOR, Tile.DOOR, Tile.EXIT)
# walls block sight, doors dont
TRANSPARENT = (Tile.FLOOR, Tile.CORRIDOR, Tile.DOOR, Tile.EXIT)


class ItemKind(str, Enum):
    FOOD = "food"
    ELIXIR = "elixir"
    SCROLL = "scroll"
    WEAPON = "weapon"
    TREASURE = "treasure"
    KEY = "key"


class Stat(str, Enum):
    HEALTH = "health"
    MAX_HEALTH = "max_health"
    AGILITY = "agility"
    STRENGTH = "strength"


class EnemyKind(str, Enum):
    ZOMBIE = "zombie"
    VAMPIRE = "vampire"
    GHOST = "ghost"
    OGRE = "ogre"
    SNAKE = "snake"
    MIMIC = "mimic"


STAT_LABELS = {
    Stat.HEALTH: "health",
    Stat.MAX_HEALTH: "max hp",
    Stat.AGILITY: "agility",
    Stat.STRENGTH: "strength",
}

ITEM_SYMBOL = {
    ItemKind.FOOD: "%",
    ItemKind.ELIXIR: "!",
    ItemKind.SCROLL: "?",
    ItemKind.WEAPON: ")",
    ItemKind.TREASURE: "*",
    ItemKind.KEY: "&",
}

ENEMY_SYMBOL = {
    EnemyKind.ZOMBIE: "z",
    EnemyKind.VAMPIRE: "v",
    EnemyKind.GHOST: "g",
    EnemyKind.OGRE: "O",
    EnemyKind.SNAKE: "s",
    EnemyKind.MIMIC: "m",
}

ENEMY_COLOR = {
    EnemyKind.ZOMBIE: "green",
    EnemyKind.VAMPIRE: "red",
    EnemyKind.GHOST: "white",
    EnemyKind.OGRE: "yellow",
    EnemyKind.SNAKE: "white",
    EnemyKind.MIMIC: "white",
}

KEY_COLORS = ("red", "green", "blue", "yellow")
