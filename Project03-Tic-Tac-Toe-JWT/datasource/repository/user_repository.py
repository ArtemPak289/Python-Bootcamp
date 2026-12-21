from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from datasource.db import db
from datasource.mapper.user_mapper import UserMapper
from datasource.model.user_entity import UserEntity
from datasource.repository.user_repository_interface import UserRepositoryInterface
from domain.model.user import User


class UserRepository(UserRepositoryInterface):
    """SQLAlchemy-backed repository for User entities."""

    def save_user(self, user: User) -> None:
        entity = UserMapper.to_datasource(user)
        db.session.merge(entity)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise

    def get_by_id(self, user_id: UUID) -> User | None:
        entity = db.session.get(UserEntity, user_id)
        if entity is None:
            return None
        return UserMapper.to_domain(entity)

    def get_by_login(self, login: str) -> User | None:
        stmt = select(UserEntity).where(UserEntity.login == login)
        entity = db.session.scalar(stmt)
        if entity is None:
            return None
        return UserMapper.to_domain(entity)
