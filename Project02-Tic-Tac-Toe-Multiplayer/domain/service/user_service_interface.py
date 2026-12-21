from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.user import User


class UserServiceInterface(ABC):
    """Abstract service interface for user management."""

    @abstractmethod
    def create_user(self, login: str, password: str) -> User:
        """Create and persist a new user."""

    @abstractmethod
    def get_user_by_id(self, user_id: UUID) -> User | None:
        """Retrieve a user by UUID."""

    @abstractmethod
    def get_user_by_login(self, login: str) -> User | None:
        """Retrieve a user by login."""
