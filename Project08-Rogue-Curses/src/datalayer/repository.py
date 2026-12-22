"""Task 5 - json storage for the current run and the leaderboard."""

import json
import os
from pathlib import Path

from config import SAVE_FILE, STATS_FILE, LEADERBOARD_SIZE

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _read(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def _write(path, payload):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    tmp = str(path) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False)
    os.replace(tmp, path)       # atomic, so a crash can't corrupt the save


class SaveRepository:
    """Holds one in progress session."""

    def __init__(self, path=None):
        self.path = Path(path) if path else DATA_DIR / SAVE_FILE

    def exists(self) -> bool:
        return self.path.is_file()

    def load(self):
        return _read(self.path)

    def save(self, state: dict):
        _write(self.path, state)

    def clear(self):
        try:
            os.remove(self.path)
        except OSError:
            pass


class StatsRepository:
    """Every finished run, best treasure first."""

    def __init__(self, path=None):
        self.path = Path(path) if path else DATA_DIR / STATS_FILE

    def all(self) -> list:
        data = _read(self.path)
        return data if isinstance(data, list) else []

    def add(self, record: dict):
        rows = self.all()
        rows.append(record)
        rows.sort(key=lambda r: (r.get("treasures", 0), r.get("level", 0)),
                  reverse=True)
        _write(self.path, rows[:200])

    def top(self, limit: int = LEADERBOARD_SIZE) -> list:
        return self.all()[:limit]
