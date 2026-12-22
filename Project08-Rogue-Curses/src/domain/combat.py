"""Task 2 - fight math. 3 stages: hit roll, damage roll, apply."""

from domain.enums import EnemyKind, Stat
from domain import factory

SLEEP_CHANCE = 0.3
VAMP_DRAIN = 2


def hit_chance(att_agi: int, def_agi: int) -> float:
    """Pure agility duel, clamped so nothing is a sure thing."""
    return max(0.1, min(0.9, 0.5 + 0.035 * (att_agi - def_agi)))


def rolls_hit(rng, att_agi, def_agi) -> bool:
    return rng.random() < hit_chance(att_agi, def_agi)


def damage(rng, strength: int, agility: int, weapon=None) -> int:
    base = rng.randint(max(1, int(strength * 0.7)), max(2, int(strength * 1.3)))
    if weapon is None:
        return max(1, base)
    # weapon changes the formula: flat bonus + a bit of agility
    return max(1, base + weapon.strength + agility // 6)


def player_attacks(game, enemy) -> list:
    """Returns log lines."""
    rng = game.rng
    p = game.player
    out = []

    if enemy.kind == EnemyKind.MIMIC.value and not enemy.revealed:
        enemy.revealed = True
        out.append("the item was a mimic!")
    enemy.invisible = False
    enemy.chasing = True

    # vampire always dodges the very first swing
    if enemy.kind == EnemyKind.VAMPIRE.value and not enemy.first_miss:
        enemy.first_miss = True
        out.append("your first strike passes right through the vampire")
        return out

    if not rolls_hit(rng, p.agility, enemy.agility):
        out.append(f"you miss the {enemy.kind}")
        return out

    dmg = damage(rng, p.strength, p.agility, p.weapon)
    enemy.health -= dmg
    game.stats.hits_dealt += 1
    out.append(f"you hit the {enemy.kind} for {dmg}")

    if not enemy.alive:
        gold = int(enemy.gold * rng.uniform(0.7, 1.3))
        gold = max(1, gold)
        p.backpack.add(factory.make_treasure(rng, gold))
        game.stats.kills += 1
        game.stats.treasures = p.backpack.treasure
        out.append(f"the {enemy.kind} dies, {gold} gold")
    elif enemy.kind == EnemyKind.OGRE.value and enemy.rest > 0:
        # ogre is resting -> free guaranteed counter
        out += _land_on_player(game, enemy, guaranteed=True,
                               prefix="the ogre counterattacks")
    return out


def enemy_attacks(game, enemy) -> list:
    if enemy.kind == EnemyKind.OGRE.value:
        enemy.rest = 1
    return _land_on_player(game, enemy)


def _land_on_player(game, enemy, guaranteed=False, prefix=None) -> list:
    rng = game.rng
    p = game.player
    out = []
    name = prefix or f"the {enemy.kind}"

    if not guaranteed and not rolls_hit(rng, enemy.agility, p.agility):
        out.append(f"{name} misses you")
        return out

    dmg = damage(rng, enemy.strength, enemy.agility)
    p.health -= dmg
    game.stats.hits_taken += 1
    out.append(f"{name} hits you for {dmg}")

    if enemy.kind == EnemyKind.VAMPIRE.value:
        p.max_health = max(10, p.max_health - VAMP_DRAIN)
        p.health = min(p.health, p.max_health)
        out.append(f"the bite drains {VAMP_DRAIN} max hp")
    elif enemy.kind == EnemyKind.SNAKE.value and rng.random() < SLEEP_CHANCE:
        p.sleep = 1
        out.append("the snake mage puts you to sleep")
    return out
