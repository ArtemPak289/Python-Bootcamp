from __future__ import annotations

from enum import Enum


class GameState(str, Enum):
    """Possible states of a Tic-Tac-Toe game."""

    WAITING_FOR_PLAYERS = "waiting_for_players"
    PLAYER_TURN = "player_turn"
    DRAW = "draw"
    VICTORY = "victory"
