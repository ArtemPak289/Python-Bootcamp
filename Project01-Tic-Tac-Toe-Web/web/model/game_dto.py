from __future__ import annotations

from typing import Any
from uuid import UUID

from web.model.game_board_dto import GameBoardDTO


class GameDTO:
    """Web layer DTO representing a current Tic-Tac-Toe game."""

    def __init__(
        self,
        game_id: str,
        board: GameBoardDTO,
        game_over: bool | None = None,
        winner: int | None = None,
    ) -> None:
        self.id: str = game_id
        self.board: GameBoardDTO = board
        self.game_over: bool | None = game_over
        self.winner: int | None = winner

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "id": self.id,
            "board": self.board.to_list(),
        }
        if self.game_over is not None:
            payload["game_over"] = self.game_over
            payload["winner"] = self.winner
        return payload

    @classmethod
    def from_dict(cls, data: Any, url_game_id: str) -> GameDTO:
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")

        try:
            url_uuid = UUID(url_game_id)
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Invalid game UUID: '{url_game_id}'.") from exc

        body_id = data.get("id")
        if body_id is not None:
            if not isinstance(body_id, str):
                raise ValueError("Game ID in request body must be a valid UUID string.")
            try:
                body_uuid = UUID(body_id)
            except (ValueError, TypeError) as exc:
                raise ValueError("Game ID in request body is not a valid UUID.") from exc
            if body_uuid != url_uuid:
                raise ValueError("Game ID in request body does not match URL game UUID.")

        if "board" not in data:
            raise ValueError("Missing required field 'board'.")

        board_dto = GameBoardDTO.from_raw(data["board"])
        return cls(game_id=str(url_uuid), board=board_dto)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, GameDTO):
            return NotImplemented
        return self.id == other.id and self.board == other.board

    def __repr__(self) -> str:
        return f"GameDTO(id={self.id!r}, board={self.board!r})"
