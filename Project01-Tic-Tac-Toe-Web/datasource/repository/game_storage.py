from __future__ import annotations

from threading import RLock
from uuid import UUID

from datasource.model.game_entity import GameEntity


class GameStorage:
    """Thread-safe in-memory storage for current games."""

    def __init__(self) -> None:
        self._lock = RLock()
        self._games: dict[UUID, GameEntity] = {}

    def save(self, game: GameEntity) -> None:
        with self._lock:
            self._games[game.id] = game.copy()

    def get(self, game_id: UUID) -> GameEntity | None:
        with self._lock:
            entity = self._games.get(game_id)
            return entity.copy() if entity is not None else None

    def exists(self, game_id: UUID) -> bool:
        with self._lock:
            return game_id in self._games

    def delete(self, game_id: UUID) -> bool:
        with self._lock:
            return self._games.pop(game_id, None) is not None

    def get_all(self) -> dict[UUID, GameEntity]:
        with self._lock:
            return {gid: entity.copy() for gid, entity in self._games.items()}
