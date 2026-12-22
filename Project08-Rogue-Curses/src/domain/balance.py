"""Task 7 - auto difficulty.

Watches how rough the last few levels were and tweaks what the generator
spawns next.
"""


class Balance:
    WINDOW = 3

    def __init__(self):
        self.history = []     # fraction of max hp lost per level
        self.food_used = 0
        self.last_hp = None

    def start_level(self, player):
        self.last_hp = player.health / max(1, player.max_health)

    def end_level(self, player, food_used: int):
        now = player.health / max(1, player.max_health)
        prev = 1.0 if self.last_hp is None else self.last_hp
        lost = max(0.0, prev - now)
        self.history.append(round(lost, 3))
        self.food_used = food_used

    @property
    def pressure(self) -> float:
        """0 = cruising, 1 = getting wrecked."""
        if not self.history:
            return 0.4
        recent = self.history[-self.WINDOW:]
        return min(1.0, sum(recent) / len(recent) * 1.6)

    def tuning(self, index: int) -> dict:
        p = self.pressure
        if p < 0.25:            # too easy, crank it
            return {"enemies": 1.3, "items": 0.8, "power": 1.12, "heal": 1.0}
        if p > 0.6:             # struggling, help out
            return {"enemies": 0.7, "items": 1.35, "power": 0.9, "heal": 1.5}
        return {"enemies": 1.0, "items": 1.0, "power": 1.0, "heal": 1.0}

    def to_dict(self):
        return {"history": self.history, "food_used": self.food_used,
                "last_hp": self.last_hp}

    @classmethod
    def from_dict(cls, d):
        b = cls()
        b.history = list(d.get("history", []))
        b.food_used = d.get("food_used", 0)
        b.last_hp = d.get("last_hp")
        return b
