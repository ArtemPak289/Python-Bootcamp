from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.game import Game


class GameRepositoryInterface(ABC):
    """Abstract repository interface for persisting and retrieving games."""

    @abstractmethod
    def save_game(self, game: Game) -> None:
        """Save the current game state."""

    @abstractmethod
    def get_game(self, game_id: UUID) -> Game | None:
        """Retrieve a game by its UUID, or None if not found."""
