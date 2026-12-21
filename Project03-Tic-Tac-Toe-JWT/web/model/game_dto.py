from __future__ import annotations

from typing import Any

from web.model.game_board_dto import GameBoardDTO


class GameDTO:
    """Web layer DTO representing a Tic-Tac-Toe game."""

    def __init__(
        self,
        game_id: str,
        board: GameBoardDTO,
        state: str,
        player_x_id: str | None = None,
        player_o_id: str | None = None,
        is_vs_computer: bool = False,
        current_turn_player_id: str | None = None,
        winner_id: str | None = None,
        marks: dict[str, str] | None = None,
        game_over: bool | None = None,
        created_at: str | None = None,
    ) -> None:
        self.id: str = game_id
        self.board: GameBoardDTO = board
        self.state: str = state
        self.player_x_id: str | None = player_x_id
        self.player_o_id: str | None = player_o_id
        self.is_vs_computer: bool = is_vs_computer
        self.current_turn_player_id: str | None = current_turn_player_id
        self.winner_id: str | None = winner_id
        self.marks: dict[str, str] = marks if marks is not None else {}
        self.game_over: bool | None = game_over
        self.created_at: str | None = created_at

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "id": self.id,
            "board": self.board.to_list(),
            "state": self.state,
            "player_x_id": self.player_x_id,
            "player_o_id": self.player_o_id,
            "is_vs_computer": self.is_vs_computer,
            "current_turn_player_id": self.current_turn_player_id,
            "winner_id": self.winner_id,
            "marks": self.marks,
            "created_at": self.created_at,
        }
        if self.game_over is not None:
            payload["game_over"] = self.game_over
        return payload

    @classmethod
    def from_move_dict(cls, data: Any, url_game_id: str) -> GameBoardDTO:
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")

        body_id = data.get("id")
        if body_id is not None:
            if not isinstance(body_id, str) or body_id.strip() != url_game_id.strip():
                raise ValueError("Game ID in request body does not match URL game UUID.")

        if "board" not in data:
            raise ValueError("Missing required field 'board'.")

        return GameBoardDTO.from_raw(data["board"])

    def __repr__(self) -> str:
        return f"GameDTO(id={self.id!r}, state={self.state!r})"
