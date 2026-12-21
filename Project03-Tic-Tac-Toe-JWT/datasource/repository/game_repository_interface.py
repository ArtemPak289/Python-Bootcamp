from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.game import Game
from domain.model.player_stats import PlayerStats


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

    @abstractmethod
    def get_completed_games_by_user(self, user_id: UUID) -> list[Game]:
        """Retrieve all completed games (victory or draw) for the given user UUID."""

    @abstractmethod
    def get_top_players(self, limit: int) -> list[PlayerStats]:
        """Retrieve the top N players sorted by win rate (wins / total_completed) descending."""
