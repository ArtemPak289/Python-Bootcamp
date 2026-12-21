from __future__ import annotations

from typing import Any

from domain.model.game_board import BOARD_SIZE


class GameBoardDTO:
    """Web layer DTO representing a Tic-Tac-Toe board."""

    def __init__(self, matrix: list[list[int]]) -> None:
        self.matrix: list[list[int]] = [list(row) for row in matrix]

    def to_list(self) -> list[list[int]]:
        return [list(row) for row in self.matrix]

    @classmethod
    def from_raw(cls, raw_board: Any) -> GameBoardDTO:
        if not isinstance(raw_board, list) or len(raw_board) != BOARD_SIZE:
            raise ValueError(f"Board must be a {BOARD_SIZE}x{BOARD_SIZE} matrix.")

        parsed_matrix: list[list[int]] = []
        for r, row in enumerate(raw_board):
            if not isinstance(row, list) or len(row) != BOARD_SIZE:
                raise ValueError(f"Row {r} must contain exactly {BOARD_SIZE} cells.")
            parsed_row: list[int] = []
            for c, cell in enumerate(row):
                if isinstance(cell, bool) or not isinstance(cell, int):
                    raise ValueError(f"Cell at ({r}, {c}) must be an integer.")
                parsed_row.append(cell)
            parsed_matrix.append(parsed_row)

        return cls(parsed_matrix)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GameBoardDTO):
            return NotImplemented
        return self.matrix == other.matrix

    def __repr__(self) -> str:
        return f"GameBoardDTO(matrix={self.matrix!r})"
