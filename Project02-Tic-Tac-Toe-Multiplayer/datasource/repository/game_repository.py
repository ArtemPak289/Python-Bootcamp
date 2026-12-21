from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from datasource.db import db
from datasource.mapper.game_mapper import GameMapper
from datasource.model.game_entity import GameEntity
from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.game import Game
from domain.model.game_state import GameState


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
