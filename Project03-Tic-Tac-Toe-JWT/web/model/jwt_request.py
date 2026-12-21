from __future__ import annotations

from typing import Any


class JwtRequest:
    """Web layer model for JWT authentication requests."""

    def __init__(self, login: str, password: str) -> None:
        self.login: str = login
        self.password: str = password

    @classmethod
    def from_dict(cls, data: Any) -> JwtRequest:
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")

        login = data.get("login")
        password = data.get("password")

        if not isinstance(login, str) or not login.strip():
            raise ValueError("Field 'login' must be a non-empty string.")
        if not isinstance(password, str) or not password:
            raise ValueError("Field 'password' must be a non-empty string.")

        return cls(login=login.strip(), password=password)

    def __repr__(self) -> str:
        return f"JwtRequest(login={self.login!r})"
