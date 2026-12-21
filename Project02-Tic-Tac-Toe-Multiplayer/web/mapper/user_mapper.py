from __future__ import annotations

from domain.model.user import User
from web.model.user_dto import UserDTO


class UserMapper:
    """Mapper between domain User and web UserDTO."""

    @staticmethod
    def to_web(domain_user: User) -> UserDTO:
        return UserDTO(
            user_id=str(domain_user.id),
            login=domain_user.login,
        )
