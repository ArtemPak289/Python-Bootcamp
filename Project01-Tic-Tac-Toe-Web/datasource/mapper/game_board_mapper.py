from __future__ import annotations

from datasource.model.game_board_entity import GameBoardEntity
from domain.model.game_board import GameBoard


class GameBoardMapper:
    """Mapper between domain GameBoard and datasource GameBoardEntity."""

    @staticmethod
    def to_datasource(domain_board: GameBoard) -> GameBoardEntity:
        return GameBoardEntity(matrix=domain_board.matrix)

    @staticmethod
    def to_domain(entity: GameBoardEntity) -> GameBoard:
        return GameBoard(matrix=entity.matrix)
