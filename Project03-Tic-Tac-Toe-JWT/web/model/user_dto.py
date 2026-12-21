from __future__ import annotations

from typing import Any


class UserDTO:
    """Web layer DTO representing public user information."""

    def __init__(self, user_id: str, login: str) -> None:
        self.id: str = user_id
        self.login: str = login

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "login": self.login,
        }

    def __repr__(self) -> str:
        return f"UserDTO(id={self.id!r}, login={self.login!r})"
