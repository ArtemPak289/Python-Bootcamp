from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.game import Game


class GameRepositoryInterface(ABC):
    """Abstract repository interface for persisting and retrieving games."""

    @abstractmethod
    def save_game(self, game: Game) -> None:
        """Persist the given game."""

    @abstractmethod
    def get_game(self, game_id: UUID) -> Game | None:
        """Retrieve a game by UUID, or None if not found."""

    @abstractmethod
    def get_game_for_update(self, game_id: UUID) -> Game | None:
        """Retrieve a game by UUID with a row-level lock when supported by the DB."""

    @abstractmethod
    def get_available_games(self) -> list[Game]:
        """Retrieve all games currently waiting for players."""
