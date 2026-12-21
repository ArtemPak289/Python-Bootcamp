from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.user import User


class UserRepositoryInterface(ABC):
    """Abstract repository interface for persisting and retrieving users."""

    @abstractmethod
    def save_user(self, user: User) -> None:
        """Persist a user."""

    @abstractmethod
    def get_by_id(self, user_id: UUID) -> User | None:
        """Retrieve a user by UUID, or None if not found."""

    @abstractmethod
    def get_by_login(self, login: str) -> User | None:
        """Retrieve a user by login, or None if not found."""
