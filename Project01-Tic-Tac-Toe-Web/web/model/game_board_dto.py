from __future__ import annotations

from typing import Any


class GameBoardDTO:
    """Web layer DTO representing a Tic-Tac-Toe game board."""

    def __init__(self, matrix: list[list[int]]) -> None:
        self.matrix: list[list[int]] = [list(row) if isinstance(row, list) else row for row in matrix]

    def to_list(self) -> list[list[int]]:
        return [list(row) for row in self.matrix]

    @classmethod
    def from_raw(cls, raw_board: Any) -> GameBoardDTO:
        if isinstance(raw_board, dict) and "matrix" in raw_board:
            raw_board = raw_board["matrix"]
        if not isinstance(raw_board, list) or not all(isinstance(row, list) for row in raw_board):
            raise ValueError("Field 'board' must be a 3x3 integer matrix.")
        return cls(matrix=raw_board)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GameBoardDTO):
            return NotImplemented
        return self.matrix == other.matrix

    def __repr__(self) -> str:
        return f"GameBoardDTO(matrix={self.matrix!r})"
