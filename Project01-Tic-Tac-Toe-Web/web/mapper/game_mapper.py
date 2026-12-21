from __future__ import annotations

from uuid import UUID

from domain.model.game import Game
from web.mapper.game_board_mapper import GameBoardMapper
from web.model.game_dto import GameDTO


class GameMapper:
    """Mapper between domain Game and web GameDTO."""

    @staticmethod
    def to_web(
        domain_game: Game,
        game_over: bool | None = None,
        winner: int | None = None,
    ) -> GameDTO:
        return GameDTO(
            game_id=str(domain_game.id),
            board=GameBoardMapper.to_web(domain_game.board),
            game_over=game_over,
            winner=winner,
        )

    @staticmethod
    def to_domain(dto: GameDTO) -> Game:
        try:
            game_uuid = UUID(dto.id)
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Invalid game UUID: '{dto.id}'.") from exc

        return Game(
            game_id=game_uuid,
            board=GameBoardMapper.to_domain(dto.board),
        )
