"""Factories for enemies and items, scaled by dungeon depth."""

from domain.enums import EnemyKind, ItemKind, Stat, KEY_COLORS
from domain.entities import Enemy, Item

ENEMY_BASE = {
    EnemyKind.ZOMBIE:  {"health": 20, "agility": 4,  "strength": 7,  "hostility": 4},
    EnemyKind.VAMPIRE: {"health": 24, "agility": 11, "strength": 8,  "hostility": 8},
    EnemyKind.GHOST:   {"health": 12, "agility": 13, "strength": 5,  "hostility": 3},
    EnemyKind.OGRE:    {"health": 34, "agility": 3,  "strength": 13, "hostility": 5},
    EnemyKind.SNAKE:   {"health": 16, "agility": 14, "strength": 7,  "hostility": 7},
    EnemyKind.MIMIC:   {"health": 24, "agility": 12, "strength": 4,  "hostility": 1},
}

FOODS = (("ration", 26), ("apple", 18), ("slab of meat", 38), ("bread", 22))

WEAPONS = (
    ("dagger", 3), ("short sword", 5), ("mace", 6),
    ("spear", 4), ("axe", 8), ("claymore", 10),
)

ELIXIR_NAMES = {
    Stat.STRENGTH: "elixir of might",
    Stat.AGILITY: "elixir of cat",
    Stat.MAX_HEALTH: "elixir of life",
}
SCROLL_NAMES = {
    Stat.STRENGTH: "scroll of power",
    Stat.AGILITY: "scroll of grace",
    Stat.MAX_HEALTH: "scroll of vigor",
}


def spawn_weights(index: int) -> dict:
    """Nastier stuff shows up deeper down."""
    return {
        EnemyKind.ZOMBIE: 10.0,
        EnemyKind.GHOST: 6.0,
        EnemyKind.SNAKE: 2.0 + index * 0.6,
        EnemyKind.VAMPIRE: max(0.0, index - 2) * 0.9,
        EnemyKind.OGRE: max(0.0, index - 4) * 0.8,
        EnemyKind.MIMIC: max(0.0, index - 3) * 0.5,
    }


def pick_kind(rng, index: int) -> EnemyKind:
    w = spawn_weights(index)
    kinds = list(w)
    return rng.choices(kinds, weights=[w[k] for k in kinds], k=1)[0]


def make_enemy(rng, kind: EnemyKind, index: int, power: float = 1.0) -> Enemy:
    base = ENEMY_BASE[kind]
    hp_mul = (1.0 + 0.07 * (index - 1)) * power
    st_mul = (1.0 + 0.04 * (index - 1)) * power
    ag_mul = 1.0 + 0.04 * (index - 1)

    hp = max(4, int(base["health"] * hp_mul))
    e = Enemy(
        kind=kind.value,
        max_health=hp,
        health=hp,
        strength=max(2, int(base["strength"] * st_mul)),
        agility=max(1, int(base["agility"] * ag_mul)),
        hostility=base["hostility"],
    )
    e.gold = int((e.hostility * 2 + e.strength + e.agility + e.max_health // 3)
                 * (1.0 + 0.09 * (index - 1)))
    if kind == EnemyKind.GHOST:
        e.invisible = True
    if kind == EnemyKind.MIMIC:
        e.revealed = False
        e.disguise = rng.choice(("%", "!", "?", ")"))
    if kind == EnemyKind.SNAKE:
        e.dx = rng.choice((-1, 1))
        e.dy = rng.choice((-1, 1))
    return e


def make_food(rng, heal_mul: float = 1.0) -> Item:
    name, heal = rng.choice(FOODS)
    return Item(kind=ItemKind.FOOD.value, name=name, subtype=Stat.HEALTH.value,
                health=max(5, int(heal * heal_mul)))


def make_weapon(rng, index: int) -> Item:
    top = min(len(WEAPONS), 2 + index // 4)
    name, power = WEAPONS[rng.randrange(top)]
    return Item(kind=ItemKind.WEAPON.value, name=name, subtype="blade",
                strength=power + rng.randint(0, index // 6))


# hp bonuses are bigger because 1 point of hp is worth much less than
# 1 point of strength
BONUS = {Stat.MAX_HEALTH: (8, 15), Stat.AGILITY: (3, 6), Stat.STRENGTH: (3, 6)}
SCROLL_BONUS = {Stat.MAX_HEALTH: (4, 9), Stat.AGILITY: (1, 3), Stat.STRENGTH: (1, 3)}


def make_elixir(rng) -> Item:
    stat = rng.choice((Stat.STRENGTH, Stat.AGILITY, Stat.MAX_HEALTH))
    amount = rng.randint(*BONUS[stat])
    it = Item(kind=ItemKind.ELIXIR.value, name=ELIXIR_NAMES[stat],
              subtype=stat.value, duration=rng.randint(20, 45))
    setattr(it, stat.value, amount)
    return it


def make_scroll(rng) -> Item:
    stat = rng.choice((Stat.STRENGTH, Stat.AGILITY, Stat.MAX_HEALTH))
    amount = rng.randint(*SCROLL_BONUS[stat])
    it = Item(kind=ItemKind.SCROLL.value, name=SCROLL_NAMES[stat],
              subtype=stat.value)
    setattr(it, stat.value, amount)
    return it


def make_key(color: str) -> Item:
    return Item(kind=ItemKind.KEY.value, name=f"{color} key", subtype=color)


def make_treasure(rng, amount: int) -> Item:
    return Item(kind=ItemKind.TREASURE.value, name="gold", cost=amount)


def random_item(rng, index: int, tuning: dict) -> Item:
    """Good stuff thins out the deeper u go."""
    heal = tuning.get("heal", 1.0)
    weights = [
        (ItemKind.FOOD, 13.0 * heal),
        (ItemKind.ELIXIR, 6.0),
        (ItemKind.SCROLL, 5.5),
        (ItemKind.WEAPON, 4.0),
    ]
    kinds = [k for k, _ in weights]
    kind = rng.choices(kinds, weights=[w for _, w in weights], k=1)[0]
    if kind == ItemKind.FOOD:
        return make_food(rng, heal)
    if kind == ItemKind.ELIXIR:
        return make_elixir(rng)
    if kind == ItemKind.SCROLL:
        return make_scroll(rng)
    return make_weapon(rng, index)


__all__ = [
    "ENEMY_BASE", "WEAPONS", "KEY_COLORS", "pick_kind", "make_enemy",
    "make_food", "make_weapon", "make_elixir", "make_scroll", "make_key",
    "make_treasure", "random_item",
]
