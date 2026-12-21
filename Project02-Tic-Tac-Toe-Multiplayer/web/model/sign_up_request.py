from __future__ import annotations

from typing import Any

MAX_LOGIN_LENGTH = 128


class SignUpRequest:
    """Web layer model for user registration requests."""

    def __init__(self, login: str, password: str) -> None:
        self.login: str = login
        self.password: str = password

    @classmethod
    def from_dict(cls, data: Any) -> SignUpRequest:
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")

        login = data.get("login")
        password = data.get("password")

        if not isinstance(login, str) or not login.strip():
            raise ValueError("Field 'login' must be a non-empty string.")
        clean_login = login.strip()
        if len(clean_login) > MAX_LOGIN_LENGTH:
            raise ValueError(f"Field 'login' must not exceed {MAX_LOGIN_LENGTH} characters.")
        if ":" in clean_login:
            raise ValueError("Field 'login' must not contain ':'.")
        if not isinstance(password, str) or not password:
            raise ValueError("Field 'password' must be a non-empty string.")

        return cls(login=clean_login, password=password)

    def __repr__(self) -> str:
        return f"SignUpRequest(login={self.login!r})"
