from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from uuid import UUID

if TYPE_CHECKING:
    from web.model.jwt_request import JwtRequest
    from web.model.jwt_response import JwtResponse
    from web.model.sign_up_request import SignUpRequest


class AuthServiceInterface(ABC):
    """Abstract service interface for user registration and JWT authorization."""

    @abstractmethod
    def register(self, sign_up_request: SignUpRequest) -> bool:
        """Register a new user and return True on success."""

    @abstractmethod
    def authorize(self, jwt_request: JwtRequest) -> JwtResponse:
        """Validate user credentials and return a JwtResponse with access and refresh tokens."""

    @abstractmethod
    def refresh_access_token(self, refresh_token: str) -> JwtResponse:
        """Generate a new accessToken using a valid, non-revoked refreshToken."""

    @abstractmethod
    def refresh_refresh_token(
        self,
        refresh_token: str,
        expected_user_id: UUID | None = None,
    ) -> JwtResponse:
        """Rotate accessToken and refreshToken, revoking the previous refreshToken (single-use)."""
