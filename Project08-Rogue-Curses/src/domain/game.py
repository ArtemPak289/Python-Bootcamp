"""Game session - ties the whole domain together. Turn based: nothing in the
world moves until the player acts."""

from __future__ import annotations

import random

from config import MAX_LEVEL
from domain import ai, combat
from domain.balance import Balance
from domain.entities import Character, Effect, Item
from domain.enums import ItemKind, Stat
from domain.generator import Generator
from domain.stats import Stats
from domain.vision import visible_cells

# screen y grows down, so (0,1) is south
FACE_OF = {(1, 0): 0, (1, 1): 1, (0, 1): 2, (-1, 1): 3,
           (-1, 0): 4, (-1, -1): 5, (0, -1): 6, (1, -1): 7}
VEC_OF = {v: k for k, v in FACE_OF.items()}

LOG_KEEP = 40


class Game:
    def __init__(self, save_repo=None, stats_repo=None):
        self.save_repo = save_repo
        self.stats_repo = stats_repo
        self.rng = random.Random()
        self.seed = 0
        self.level_index = 1
        self.level = None
        self.player = Character()
        self.stats = Stats()
        self.balance = Balance()
        self.messages = []
        self.visible = set()
        self.turn = 0
        self.over = False
        self.won = False
        self.mode3d = False

    # ------------------------------------------------------------------ #
    def new_game(self, seed=None):
        self.seed = seed if seed is not None else random.randrange(1 << 30)
        self.rng = random.Random(self.seed ^ 0xC0FFEE)
        self.level_index = 1
        self.player = Character()
        self.stats = Stats()
        self.balance = Balance()
        self.messages = []
        self.turn = 0
        self.over = False
        self.won = False
        self._starting_kit()
        self._build_level()
        self.log("you enter the dungeon. find the way down")

    def _starting_kit(self):
        """Nobody walks in empty handed."""
        from domain import factory
        self.player.weapon = factory.make_weapon(self.rng, 1)
        for _ in range(2):
            self.player.backpack.add(factory.make_food(self.rng))

    def _build_level(self):
        """Level rng comes from the session seed, so a save rebuilds the same
        dungeon."""
        lvl_rng = random.Random(self.seed * 1000003 + self.level_index)
        gen = Generator(lvl_rng)
        self.level = gen.generate(self.level_index,
                                  self.balance.tuning(self.level_index))
        room = self.level.rooms[self.level.start_room]
        self.player.x, self.player.y = room.random_inner(lvl_rng)
        self.balance.start_level(self.player)
        self.update_vision()

    def log(self, text):
        if text:
            self.messages.append(text)
            del self.messages[:-LOG_KEEP]

    @property
    def last_message(self) -> str:
        return self.messages[-1] if self.messages else ""

    def update_vision(self):
        self.visible = visible_cells(self.level, self.player.x, self.player.y)

    def free_cell(self, x, y) -> bool:
        if not self.level.walkable(x, y):
            return False
        lock = self.level.locks.get((x, y))
        if lock is not None and lock not in self.player.backpack.keys:
            return False
        if (x, y) == (self.player.x, self.player.y):
            return False
        return self.level.enemy_at(x, y) is None

    # --- player actions ------------------------------------------------ #
    def move_player(self, dx, dy) -> bool:
        if self.over:
            return False
        p = self.player
        p.facing = FACE_OF.get((dx, dy), p.facing)

        if p.sleep > 0:
            p.sleep -= 1
            self.log("you are fast asleep")
            self._world_turn()
            return True

        nx, ny = p.x + dx, p.y + dy
        enemy = self.level.enemy_at(nx, ny)
        if enemy is not None:
            for m in combat.player_attacks(self, enemy):
                self.log(m)
            self.level.enemies = [e for e in self.level.enemies if e.alive]
            self._world_turn()
            return True

        if not self.level.walkable(nx, ny):
            self.log("a wall blocks the way")
            return False

        lock = self.level.locks.get((nx, ny))
        if lock is not None:
            if lock in p.backpack.keys:
                del self.level.locks[(nx, ny)]
                self.log(f"you unlock the {lock} door")
            else:
                self.log(f"the {lock} door is locked, find the {lock} key")
                return False

        p.x, p.y = nx, ny
        self.stats.steps += 1
        self._pickup()
        self.update_vision()

        if (nx, ny) == self.level.exit_pos:
            self._next_level()
            return True

        self._world_turn()
        return True

    def move_forward(self, back=False) -> bool:
        """3d mode - step along the way ur looking."""
        dx, dy = VEC_OF[self.player.facing]
        if back:
            dx, dy = -dx, -dy
        return self.move_player(dx, dy)

    def rotate(self, step) -> bool:
        self.player.facing = (self.player.facing + step) % 8
        return False          # turning is free, no world tick

    def _pickup(self):
        it = self.level.item_at(self.player.x, self.player.y)
        if it is None:
            return
        if self.player.backpack.add(it):
            self.level.items.remove(it)
            if it.kind == ItemKind.KEY.value:
                self.log(f"you pick up the {it.subtype} key")
            else:
                self.log(f"you pick up {it.label()}")
        else:
            self.log("backpack is full, cant carry more")

    # --- items --------------------------------------------------------- #
    def _drop(self, item):
        """Weapon falls on a neighbour cell when u swap it."""
        p = self.player
        around = [(p.x + dx, p.y + dy) for dx, dy in
                  ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (1, -1), (-1, 1), (-1, -1))]
        around.append((p.x, p.y))
        for x, y in around:
            if self.level.walkable(x, y) and self.level.item_at(x, y) is None:
                item.x, item.y = x, y
                self.level.items.append(item)
                return True
        return False

    def use_weapon(self, choice) -> bool:
        """0 puts the weapon back in the bag, 1..9 wields that slot."""
        if self.over:
            return False
        p = self.player
        if choice == 0:
            if p.weapon is None:
                self.log("your hands are already empty")
                return False
            w, p.weapon = p.weapon, None
            if p.backpack.add(w):
                self.log(f"you stow the {w.name}")
            else:
                self._drop(w)
                self.log(f"no room left, the {w.name} drops")
            self._world_turn()
            return True

        w = p.backpack.take(ItemKind.WEAPON, choice - 1)
        if w is None:
            return False
        old, p.weapon = p.weapon, w
        self.log(f"you wield the {w.name}")
        if old is not None:
            if self._drop(old):
                self.log(f"the {old.name} falls to the floor")
            elif p.backpack.add(old):
                self.log(f"no floor space, you stow the {old.name}")
        self._world_turn()
        return True

    def use_food(self, choice) -> bool:
        if self.over:
            return False
        it = self.player.backpack.take(ItemKind.FOOD, choice - 1)
        if it is None:
            return False
        got = self.player.heal(it.health)
        self.stats.food += 1
        self.log(f"you eat the {it.name}, +{got} hp")
        self._world_turn()
        return True

    def use_elixir(self, choice) -> bool:
        if self.over:
            return False
        it = self.player.backpack.take(ItemKind.ELIXIR, choice - 1)
        if it is None:
            return False
        stat, amount = self._item_bonus(it)
        if stat is None:
            return False
        self._apply_bonus(stat, amount)
        self.player.effects.append(
            Effect(stat=stat, amount=amount, turns=it.duration, name=it.name))
        self.stats.elixirs += 1
        self.log(f"you drink the {it.name} (+{amount} {stat.replace('_', ' ')})")
        self._world_turn()
        return True

    def use_scroll(self, choice) -> bool:
        if self.over:
            return False
        it = self.player.backpack.take(ItemKind.SCROLL, choice - 1)
        if it is None:
            return False
        stat, amount = self._item_bonus(it)
        if stat is None:
            return False
        self._apply_bonus(stat, amount)
        self.stats.scrolls += 1
        self.log(f"you read the {it.name}, +{amount} {stat.replace('_', ' ')} forever")
        self._world_turn()
        return True

    @staticmethod
    def _item_bonus(item: Item):
        for stat in (Stat.MAX_HEALTH.value, Stat.AGILITY.value,
                     Stat.STRENGTH.value):
            if getattr(item, stat, 0):
                return stat, getattr(item, stat)
        return None, 0

    def _apply_bonus(self, stat, amount):
        p = self.player
        if stat == Stat.MAX_HEALTH.value:
            p.max_health += amount
            p.health += amount      # max hp up -> hp up by the same
        else:
            setattr(p, stat, getattr(p, stat) + amount)

    def _expire(self, eff: Effect):
        p = self.player
        if eff.stat == Stat.MAX_HEALTH.value:
            p.max_health = max(10, p.max_health - eff.amount)
            p.health -= eff.amount
            if p.health <= 0:
                p.health = 1        # elixir must never kill u
        else:
            setattr(p, eff.stat, max(1, getattr(p, eff.stat) - eff.amount))
        p.health = min(p.health, p.max_health)
        self.log(f"the {eff.name} wears off")

    def _tick_effects(self):
        for eff in list(self.player.effects):
            eff.turns -= 1
            if eff.turns <= 0:
                self.player.effects.remove(eff)
                self._expire(eff)

    # --- world --------------------------------------------------------- #
    def _world_turn(self):
        self.turn += 1
        for e in list(self.level.enemies):
            if not e.alive:
                continue
            for m in ai.take_turn(e, self):
                self.log(m)
            if not self.player.alive:
                break
        self.level.enemies = [e for e in self.level.enemies if e.alive]
        self._tick_effects()
        self.update_vision()
        if not self.player.alive:
            self.log("you die in the dark")
            self._finish("death")

    def _next_level(self):
        self.balance.end_level(self.player, self.stats.food)
        self.stats.treasures = self.player.backpack.treasure
        if self.level_index >= MAX_LEVEL:
            self.log("you climb out alive. the dungeon is beaten!")
            self._finish("win")
            return
        self.level_index += 1
        self.stats.level = self.level_index
        self.player.backpack.keys.clear()
        self._build_level()
        self.log(f"level {self.level_index}")
        self.save()

    def _finish(self, result):
        self.over = True
        self.won = result == "win"
        self.stats.treasures = self.player.backpack.treasure
        self.stats.level = max(self.stats.level, self.level_index)
        if self.stats_repo is not None:
            self.stats_repo.add(self.stats.record(result))
        if self.save_repo is not None:
            self.save_repo.clear()

    # --- persistence ---------------------------------------------------- #
    def save(self):
        if self.save_repo is not None and not self.over:
            self.save_repo.save(self.to_dict())

    def to_dict(self):
        return {
            "seed": self.seed,
            "level_index": self.level_index,
            "turn": self.turn,
            "player": self.player.to_dict(),
            "level": self.level.to_dict(),
            "stats": self.stats.to_dict(),
            "balance": self.balance.to_dict(),
            "messages": self.messages[-10:],
        }

    def load(self, data) -> bool:
        from domain.entities import Level
        if not isinstance(data, dict):
            return False
        try:
            self.seed = data["seed"]
            self.rng = random.Random(self.seed ^ 0xC0FFEE)
            self.level_index = data["level_index"]
            self.turn = data.get("turn", 0)
            self.player = Character.from_dict(data["player"])
            self.level = Level.from_dict(data["level"])
            self.stats = Stats.from_dict(data["stats"])
            self.balance = Balance.from_dict(data.get("balance", {}))
            self.messages = list(data.get("messages", []))
            self.over = False
            self.won = False
            self.update_vision()
            return True
        except (KeyError, TypeError, ValueError):
            return False
