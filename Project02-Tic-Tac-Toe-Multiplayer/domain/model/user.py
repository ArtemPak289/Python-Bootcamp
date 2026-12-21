from __future__ import annotations

from uuid import UUID, uuid4


class User:
    """Domain model representing an application user."""

    def __init__(
        self,
        login: str,
        password: str,
        user_id: UUID | None = None,
    ) -> None:
        self._id: UUID = user_id if user_id is not None else uuid4()
        self._login: str = login
        self._password: str = password

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def login(self) -> str:
        return self._login

    @property
    def password(self) -> str:
        return self._password

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, User):
            return NotImplemented
        return (
            self._id == other._id
            and self._login == other._login
            and self._password == other._password
        )

    def __repr__(self) -> str:
        return f"User(id={self._id!r}, login={self._login!r})"
