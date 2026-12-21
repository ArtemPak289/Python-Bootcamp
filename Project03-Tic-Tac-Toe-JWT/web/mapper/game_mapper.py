from __future__ import annotations

from domain.model.game import Game
from domain.model.game_state import GameState
from web.mapper.game_board_mapper import GameBoardMapper
from web.model.game_dto import GameDTO


class GameMapper:
    """Mapper between domain Game and web GameDTO."""

    @staticmethod
    def to_web(domain_game: Game) -> GameDTO:
        return GameDTO(
            game_id=str(domain_game.id),
            board=GameBoardMapper.to_web(domain_game.board),
            state=domain_game.state.value,
            player_x_id=str(domain_game.player_x_id) if domain_game.player_x_id else None,
            player_o_id=str(domain_game.player_o_id) if domain_game.player_o_id else None,
            is_vs_computer=domain_game.is_vs_computer,
            current_turn_player_id=(
                str(domain_game.current_turn_player_id)
                if domain_game.current_turn_player_id
                else None
            ),
            winner_id=str(domain_game.winner_id) if domain_game.winner_id else None,
            marks=domain_game.marks,
            game_over=domain_game.state in (GameState.DRAW, GameState.VICTORY),
            created_at=domain_game.created_at.isoformat(),
        )
