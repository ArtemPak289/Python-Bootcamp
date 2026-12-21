from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.game import Game
from domain.model.game_board import GameBoard


class GameServiceInterface(ABC):
    """Abstract service interface for Tic-Tac-Toe business logic."""

    @abstractmethod
    def create_game(self, creator_id: UUID, is_vs_computer: bool = True) -> Game:
        """Create and persist a new game against either the computer or another user."""

    @abstractmethod
    def get_available_games(self) -> list[Game]:
        """Return all games waiting for a second player."""

    @abstractmethod
    def join_game(self, game_id: UUID, user_id: UUID) -> Game:
        """Join an existing multiplayer game waiting for players."""

    @abstractmethod
    def get_game(self, game_id: UUID) -> Game | None:
        """Retrieve a game by UUID."""

    @abstractmethod
    def make_move(self, game_id: UUID, user_id: UUID, board: GameBoard) -> Game:
        """Validate and apply a player's move, updating game state and triggering AI if vs computer."""

    @abstractmethod
    def validate_board(self, game: Game) -> bool:
        """Validate the current game board (ensuring previous moves were not altered)."""

    @abstractmethod
    def is_game_over(self, game: Game) -> bool:
        """Check whether the current game has ended (win or draw)."""
