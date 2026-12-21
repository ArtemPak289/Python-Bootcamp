from __future__ import annotations

from typing import Any


class JwtResponse:
    """Web layer model for JWT authentication responses."""

    def __init__(
        self,
        access_token: str,
        refresh_token: str,
        token_type: str = "Bearer",
    ) -> None:
        self.type: str = token_type
        self.accessToken: str = access_token
        self.refreshToken: str = refresh_token

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "accessToken": self.accessToken,
            "refreshToken": self.refreshToken,
        }

    def __repr__(self) -> str:
        return f"JwtResponse(type={self.type!r})"
