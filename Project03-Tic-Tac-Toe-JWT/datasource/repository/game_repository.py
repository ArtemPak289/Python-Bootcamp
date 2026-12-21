from __future__ import annotations

from uuid import UUID

from sqlalchemy import Float, and_, case, cast, desc, func, or_, select
from sqlalchemy.exc import IntegrityError

from datasource.db import db
from datasource.mapper.game_mapper import GameMapper
from datasource.model.game_entity import GameEntity
from datasource.model.user_entity import UserEntity
from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.game import Game
from domain.model.game_state import GameState
from domain.model.player_stats import PlayerStats


class GameRepository(GameRepositoryInterface):
    """SQLAlchemy-backed repository for Game entities."""

    def save_game(self, game: Game) -> None:
        entity = GameMapper.to_datasource(game)
        db.session.merge(entity)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise

    def get_game(self, game_id: UUID) -> Game | None:
        entity = db.session.get(GameEntity, game_id)
        if entity is None:
            return None
        return GameMapper.to_domain(entity)

    def get_game_for_update(self, game_id: UUID) -> Game | None:
        stmt = select(GameEntity).where(GameEntity.id == game_id).with_for_update()
        entity = db.session.scalar(stmt)
        if entity is None:
            return None
        return GameMapper.to_domain(entity)

    def get_available_games(self) -> list[Game]:
        stmt = select(GameEntity).where(
            GameEntity.state == GameState.WAITING_FOR_PLAYERS.value
        )
        entities = db.session.scalars(stmt).all()
        return [GameMapper.to_domain(entity) for entity in entities]

    def get_completed_games_by_user(self, user_id: UUID) -> list[Game]:
        stmt = (
            select(GameEntity)
            .where(
                and_(
                    or_(
                        GameEntity.player_x_id == user_id,
                        GameEntity.player_o_id == user_id,
                    ),
                    GameEntity.state.in_(
                        [GameState.VICTORY.value, GameState.DRAW.value]
                    ),
                )
            )
            .order_by(desc(GameEntity.created_at))
        )
        entities = db.session.scalars(stmt).all()
        return [GameMapper.to_domain(entity) for entity in entities]

    def get_top_players(self, limit: int) -> list[PlayerStats]:
        completed_join_condition = and_(
            or_(
                GameEntity.player_x_id == UserEntity.id,
                GameEntity.player_o_id == UserEntity.id,
            ),
            GameEntity.state.in_([GameState.VICTORY.value, GameState.DRAW.value]),
        )

        total_completed_expr = func.count(GameEntity.id)

        wins_expr = func.coalesce(
            func.sum(
                case(
                    (
                        and_(
                            GameEntity.state == GameState.VICTORY.value,
                            GameEntity.winner_id == UserEntity.id,
                        ),
                        1,
                    ),
                    else_=0,
                )
            ),
            0,
        )

        win_ratio_expr = (
            cast(wins_expr, Float) / cast(total_completed_expr, Float)
        ).label("win_ratio")

        stmt = (
            select(
                UserEntity.id,
                UserEntity.login,
                win_ratio_expr,
            )
            .join(GameEntity, completed_join_condition)
            .group_by(UserEntity.id, UserEntity.login)
            .having(total_completed_expr > 0)
            .order_by(desc(win_ratio_expr), desc(wins_expr), UserEntity.login.asc())
            .limit(limit)
        )

        rows = db.session.execute(stmt).all()
        return [
            PlayerStats(
                user_id=row.id,
                win_ratio=float(row.win_ratio),
                login=row.login,
            )
            for row in rows
        ]
