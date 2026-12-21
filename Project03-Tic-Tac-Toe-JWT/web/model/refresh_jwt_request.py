from __future__ import annotations

from typing import Any


class RefreshJwtRequest:
    """Web layer model for JWT refresh requests."""

    def __init__(self, refresh_token: str) -> None:
        self.refreshToken: str = refresh_token

    @classmethod
    def from_dict(cls, data: Any) -> RefreshJwtRequest:
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")

        refresh_token = data.get("refreshToken")
        if refresh_token is None:
            refresh_token = data.get("refresh_token")

        if not isinstance(refresh_token, str) or not refresh_token.strip():
            raise ValueError("Field 'refreshToken' must be a non-empty string.")

        return cls(refresh_token=refresh_token.strip())

    def __repr__(self) -> str:
        return "RefreshJwtRequest(refreshToken='***')"
