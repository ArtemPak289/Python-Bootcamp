from __future__ import annotations

from domain.model.player_stats import PlayerStats
from web.model.leaderboard_entry_dto import LeaderboardEntryDTO


class LeaderboardMapper:
    """Mapper between domain PlayerStats and web LeaderboardEntryDTO."""

    @staticmethod
    def to_web(stats: PlayerStats) -> LeaderboardEntryDTO:
        return LeaderboardEntryDTO(
            user_id=str(stats.user_id),
            login=stats.login if stats.login is not None else "",
            win_ratio=stats.win_ratio,
        )
