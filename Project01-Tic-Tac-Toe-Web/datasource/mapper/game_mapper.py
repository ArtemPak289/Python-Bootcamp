from __future__ import annotations

from datasource.mapper.game_board_mapper import GameBoardMapper
from datasource.model.game_entity import GameEntity
from domain.model.game import Game


class GameMapper:
    """Mapper between domain Game and datasource GameEntity."""

    @staticmethod
    def to_datasource(domain_game: Game) -> GameEntity:
        return GameEntity(
            game_id=domain_game.id,
            board=GameBoardMapper.to_datasource(domain_game.board),
        )

    @staticmethod
    def to_domain(entity: GameEntity) -> Game:
        return Game(
            game_id=entity.id,
            board=GameBoardMapper.to_domain(entity.board),
        )
