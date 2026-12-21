from __future__ import annotations

from abc import ABC, abstractmethod

from domain.model.game import Game


class GameServiceInterface(ABC):
    """Abstract service interface for Tic-Tac-Toe business logic."""

    @abstractmethod
    def get_next_move(self, game: Game) -> Game:
        """Determine the computer's next move using the Minimax algorithm."""

    @abstractmethod
    def get_validation_error(self, game: Game) -> str | None:
        """Return an error description if the game board is invalid, else None."""

    @abstractmethod
    def validate_board(self, game: Game) -> bool:
        """Validate the current game board (ensuring previous moves were not altered)."""

    @abstractmethod
    def is_game_over(self, game: Game) -> bool:
        """Check whether the current game has ended (win or draw)."""

    @abstractmethod
    def get_winner(self, game: Game) -> int | None:
        """Return the winning mark (PLAYER or COMPUTER), or None if no winner yet."""
