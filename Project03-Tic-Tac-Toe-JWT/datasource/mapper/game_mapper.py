from __future__ import annotations

from datetime import timezone

from datasource.model.game_entity import GameEntity
from domain.model.game import Game
from domain.model.game_board import GameBoard
from domain.model.game_state import GameState


class GameMapper:
    """Mapper between domain Game and datasource GameEntity."""

    @staticmethod
    def to_datasource(domain_game: Game) -> GameEntity:
        return GameEntity(
            id=domain_game.id,
            board=domain_game.board.matrix,
            state=domain_game.state.value,
            player_x_id=domain_game.player_x_id,
            player_o_id=domain_game.player_o_id,
            is_vs_computer=domain_game.is_vs_computer,
            current_turn_player_id=domain_game.current_turn_player_id,
            winner_id=domain_game.winner_id,
            created_at=domain_game.created_at,
        )

    @staticmethod
    def to_domain(entity: GameEntity) -> Game:
        created_at = entity.created_at
        if created_at is not None and created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        return Game(
            game_id=entity.id,
            board=GameBoard(entity.board),
            state=GameState(entity.state),
            player_x_id=entity.player_x_id,
            player_o_id=entity.player_o_id,
            is_vs_computer=entity.is_vs_computer,
            current_turn_player_id=entity.current_turn_player_id,
            winner_id=entity.winner_id,
            created_at=created_at,
        )
