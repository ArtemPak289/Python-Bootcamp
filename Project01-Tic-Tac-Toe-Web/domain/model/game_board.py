from __future__ import annotations

EMPTY = 0
PLAYER = 1
COMPUTER = 2
BOARD_SIZE = 3


class GameBoard:
    """Domain model representing a Tic-Tac-Toe board as an integer matrix."""

    def __init__(self, matrix: list[list[int]] | None = None) -> None:
        if matrix is None:
            self._matrix: list[list[int]] = [
                [EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)
            ]
        else:
            self._matrix = [list(row) for row in matrix]

    @property
    def matrix(self) -> list[list[int]]:
        return [list(row) for row in self._matrix]

    def get_cell(self, row: int, col: int) -> int:
        return self._matrix[row][col]

    def set_cell(self, row: int, col: int, value: int) -> None:
        self._matrix[row][col] = value

    def copy(self) -> GameBoard:
        return GameBoard(self._matrix)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GameBoard):
            return NotImplemented
        return self._matrix == other._matrix

    def __repr__(self) -> str:
        return f"GameBoard(matrix={self._matrix!r})"
