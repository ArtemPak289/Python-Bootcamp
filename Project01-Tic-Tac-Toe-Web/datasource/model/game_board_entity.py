from __future__ import annotations


class GameBoardEntity:
    """Datasource model representing a Tic-Tac-Toe board."""

    def __init__(self, matrix: list[list[int]]) -> None:
        self._matrix: list[list[int]] = [list(row) for row in matrix]

    @property
    def matrix(self) -> list[list[int]]:
        return [list(row) for row in self._matrix]

    def copy(self) -> GameBoardEntity:
        return GameBoardEntity(self._matrix)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GameBoardEntity):
            return NotImplemented
        return self._matrix == other._matrix

    def __repr__(self) -> str:
        return f"GameBoardEntity(matrix={self._matrix!r})"
