from __future__ import annotations

from abc import ABC, abstractmethod


class RevokedTokenRepositoryInterface(ABC):
    """Abstract repository interface for revoked JWT token tracking."""

    @abstractmethod
    def is_revoked(self, jti: str) -> bool:
        """Return True if the token JTI has already been revoked."""

    @abstractmethod
    def revoke(self, jti: str) -> None:
        """Mark the given token JTI as revoked."""
