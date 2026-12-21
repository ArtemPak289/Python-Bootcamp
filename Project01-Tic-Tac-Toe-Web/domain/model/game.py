from __future__ import annotations

from uuid import UUID, uuid4

from domain.model.game_board import GameBoard


class Game:
    """Domain model representing a current Tic-Tac-Toe game."""

    def __init__(
        self,
        game_id: UUID | None = None,
        board: GameBoard | None = None,
    ) -> None:
        self._id: UUID = game_id if game_id is not None else uuid4()
        self._board: GameBoard = board.copy() if board is not None else GameBoard()

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def board(self) -> GameBoard:
        return self._board

    def copy(self) -> Game:
        return Game(game_id=self._id, board=self._board.copy())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Game):
            return NotImplemented
        return self._id == other._id and self._board == other._board

    def __repr__(self) -> str:
        return f"Game(id={self._id!r}, board={self._board!r})"
