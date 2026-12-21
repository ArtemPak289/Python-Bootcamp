from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from uuid import UUID

if TYPE_CHECKING:
    from web.model.sign_up_request import SignUpRequest


class AuthServiceInterface(ABC):
    """Abstract service interface for user registration and authorization."""

    @abstractmethod
    def register(self, sign_up_request: SignUpRequest) -> bool:
        """Register a new user and return True on success."""

    @abstractmethod
    def authorize(self, auth_header: str) -> UUID:
        """Validate Base64-encoded login:password from Authorization header and return user UUID."""
