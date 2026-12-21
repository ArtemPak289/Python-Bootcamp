from __future__ import annotations

from uuid import UUID

from datasource.mapper.game_mapper import GameMapper
from datasource.repository.game_repository_interface import GameRepositoryInterface
from datasource.repository.game_storage import GameStorage
from domain.model.game import Game


class GameRepository(GameRepositoryInterface):
    """Repository implementation backed by thread-safe GameStorage."""

    def __init__(self, storage: GameStorage) -> None:
        self._storage = storage

    def save_game(self, game: Game) -> None:
        entity = GameMapper.to_datasource(game)
        self._storage.save(entity)

    def get_game(self, game_id: UUID) -> Game | None:
        entity = self._storage.get(game_id)
        if entity is None:
            return None
        return GameMapper.to_domain(entity)
