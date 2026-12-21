from __future__ import annotations

from uuid import UUID


class PlayerStats:
    """Domain model representing a player's won games ratio for the leaderboard."""

    def __init__(
        self,
        user_id: UUID,
        win_ratio: float,
        login: str | None = None,
    ) -> None:
        self._user_id: UUID = user_id
        self._win_ratio: float = win_ratio
        self._login: str | None = login

    @property
    def user_id(self) -> UUID:
        return self._user_id

    @property
    def win_ratio(self) -> float:
        return self._win_ratio

    @property
    def login(self) -> str | None:
        return self._login

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PlayerStats):
            return NotImplemented
        return (
            self._user_id == other._user_id
            and self._win_ratio == other._win_ratio
            and self._login == other._login
        )

    def __repr__(self) -> str:
        return (
            f"PlayerStats(user_id={self._user_id!r}, "
            f"login={self._login!r}, win_ratio={self._win_ratio!r})"
        )
