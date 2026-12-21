from __future__ import annotations

from uuid import UUID

from datasource.model.game_board_entity import GameBoardEntity


class GameEntity:
    """Datasource model representing a stored Tic-Tac-Toe game."""

    def __init__(self, game_id: UUID, board: GameBoardEntity) -> None:
        self._id: UUID = game_id
        self._board: GameBoardEntity = board.copy()

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def board(self) -> GameBoardEntity:
        return self._board

    def copy(self) -> GameEntity:
        return GameEntity(game_id=self._id, board=self._board.copy())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GameEntity):
            return NotImplemented
        return self._id == other._id and self._board == other._board

    def __repr__(self) -> str:
        return f"GameEntity(id={self._id!r}, board={self._board!r})"
