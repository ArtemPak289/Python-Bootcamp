from __future__ import annotations

from typing import Any


class LeaderboardEntryDTO:
    """Web layer DTO representing a leaderboard entry."""

    def __init__(self, user_id: str, login: str, win_ratio: float) -> None:
        self.id: str = user_id
        self.login: str = login
        self.win_ratio: float = win_ratio

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "login": self.login,
            "win_ratio": self.win_ratio,
        }

    def __repr__(self) -> str:
        return (
            f"LeaderboardEntryDTO(id={self.id!r}, login={self.login!r}, "
            f"win_ratio={self.win_ratio!r})"
        )
