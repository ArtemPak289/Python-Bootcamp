from __future__ import annotations

from domain.model.game_board import GameBoard
from web.model.game_board_dto import GameBoardDTO


class GameBoardMapper:
    """Mapper between domain GameBoard and web GameBoardDTO."""

    @staticmethod
    def to_web(domain_board: GameBoard) -> GameBoardDTO:
        return GameBoardDTO(matrix=domain_board.matrix)

    @staticmethod
    def to_domain(dto: GameBoardDTO) -> GameBoard:
        return GameBoard(matrix=dto.matrix)
