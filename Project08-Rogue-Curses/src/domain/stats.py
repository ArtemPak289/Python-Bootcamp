"""Run stats + the leaderboard record."""

from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class Stats:
    treasures: int = 0
    level: int = 1
    kills: int = 0
    food: int = 0
    elixirs: int = 0
    scrolls: int = 0
    hits_dealt: int = 0
    hits_taken: int = 0
    steps: int = 0

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**{k: d.get(k, 0) for k in cls.__dataclass_fields__})

    def record(self, result: str) -> dict:
        d = self.to_dict()
        d["result"] = result
        d["date"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        return d


# cols for the leaderboard view
COLUMNS = (
    ("treasures", "Gold"),
    ("level", "Lvl"),
    ("kills", "Kills"),
    ("food", "Food"),
    ("elixirs", "Elix"),
    ("scrolls", "Scrl"),
    ("hits_dealt", "Hit"),
    ("hits_taken", "Took"),
    ("steps", "Steps"),
)
