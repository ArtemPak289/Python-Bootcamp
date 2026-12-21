from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from domain.model.game_board import MARK_SYMBOLS, PLAYER_O, PLAYER_X, GameBoard
from domain.model.game_state import GameState


class Game:
    """Domain model representing a Tic-Tac-Toe game."""

    def __init__(
        self,
        game_id: UUID | None = None,
        board: GameBoard | None = None,
        state: GameState = GameState.WAITING_FOR_PLAYERS,
        player_x_id: UUID | None = None,
        player_o_id: UUID | None = None,
        is_vs_computer: bool = False,
        current_turn_player_id: UUID | None = None,
        winner_id: UUID | None = None,
        created_at: datetime | None = None,
    ) -> None:
        self._id: UUID = game_id if game_id is not None else uuid4()
        self._board: GameBoard = board.copy() if board is not None else GameBoard()
        self._state: GameState = state
        self._player_x_id: UUID | None = player_x_id
        self._player_o_id: UUID | None = player_o_id
        self._is_vs_computer: bool = is_vs_computer
        self._current_turn_player_id: UUID | None = current_turn_player_id
        self._winner_id: UUID | None = winner_id
        self._created_at: datetime = (
            created_at if created_at is not None else datetime.now(timezone.utc)
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def board(self) -> GameBoard:
        return self._board

    @property
    def state(self) -> GameState:
        return self._state

    @state.setter
    def state(self, value: GameState) -> None:
        self._state = value

    @property
    def player_x_id(self) -> UUID | None:
        return self._player_x_id

    @player_x_id.setter
    def player_x_id(self, value: UUID | None) -> None:
        self._player_x_id = value

    @property
    def player_o_id(self) -> UUID | None:
        return self._player_o_id

    @player_o_id.setter
    def player_o_id(self, value: UUID | None) -> None:
        self._player_o_id = value

    @property
    def is_vs_computer(self) -> bool:
        return self._is_vs_computer

    @property
    def current_turn_player_id(self) -> UUID | None:
        return self._current_turn_player_id

    @current_turn_player_id.setter
    def current_turn_player_id(self, value: UUID | None) -> None:
        self._current_turn_player_id = value

    @property
    def winner_id(self) -> UUID | None:
        return self._winner_id

    @winner_id.setter
    def winner_id(self, value: UUID | None) -> None:
        self._winner_id = value

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def marks(self) -> dict[str, str]:
        """Return mapping of player identifier to their board mark symbol ('X' or 'O')."""
        result: dict[str, str] = {}
        if self._player_x_id is not None:
            result[str(self._player_x_id)] = MARK_SYMBOLS[PLAYER_X]
        if self._is_vs_computer:
            result["computer"] = MARK_SYMBOLS[PLAYER_O]
        elif self._player_o_id is not None:
            result[str(self._player_o_id)] = MARK_SYMBOLS[PLAYER_O]
        return result

    def get_player_mark(self, user_id: UUID) -> int | None:
        """Return numeric board mark (PLAYER_X or PLAYER_O) for the given user."""
        if self._player_x_id == user_id:
            return PLAYER_X
        if not self._is_vs_computer and self._player_o_id == user_id:
            return PLAYER_O
        return None

    def copy(self) -> Game:
        return Game(
            game_id=self._id,
            board=self._board.copy(),
            state=self._state,
            player_x_id=self._player_x_id,
            player_o_id=self._player_o_id,
            is_vs_computer=self._is_vs_computer,
            current_turn_player_id=self._current_turn_player_id,
            winner_id=self._winner_id,
            created_at=self._created_at,
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Game):
            return NotImplemented
        return (
            self._id == other._id
            and self._board == other._board
            and self._state == other._state
            and self._player_x_id == other._player_x_id
            and self._player_o_id == other._player_o_id
            and self._is_vs_computer == other._is_vs_computer
            and self._current_turn_player_id == other._current_turn_player_id
            and self._winner_id == other._winner_id
            and self._created_at == other._created_at
        )

    def __repr__(self) -> str:
        return (
            f"Game(id={self._id!r}, state={self._state!r}, "
            f"player_x_id={self._player_x_id!r}, player_o_id={self._player_o_id!r}, "
            f"is_vs_computer={self._is_vs_computer!r}, created_at={self._created_at!r})"
        )
