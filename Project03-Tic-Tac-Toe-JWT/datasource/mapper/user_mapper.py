from __future__ import annotations

from datasource.model.user_entity import UserEntity
from domain.model.user import User


class UserMapper:
    """Mapper between domain User and datasource UserEntity."""

    @staticmethod
    def to_datasource(domain_user: User) -> UserEntity:
        return UserEntity(
            id=domain_user.id,
            login=domain_user.login,
            password=domain_user.password,
        )

    @staticmethod
    def to_domain(entity: UserEntity) -> User:
        return User(
            user_id=entity.id,
            login=entity.login,
            password=entity.password,
        )
