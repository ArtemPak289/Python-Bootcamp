from __future__ import annotations

from typing import Any
from uuid import UUID

from flask import Response, g, jsonify, request

from domain.service.game_service_interface import GameServiceInterface
from web.mapper.game_board_mapper import GameBoardMapper
from web.mapper.game_mapper import GameMapper
from web.mapper.leaderboard_mapper import LeaderboardMapper
from web.model.game_dto import GameDTO

DEFAULT_LEADERBOARD_LIMIT = 10


class GameController:
    """Controller handling HTTP requests for Tic-Tac-Toe games."""

    def __init__(self, game_service: GameServiceInterface) -> None:
        self._game_service = game_service

    def create_game(self) -> tuple[Response, int]:
        raw_body = request.get_data(cache=True, as_text=True).strip()
        if not raw_body:
            payload: Any = {}
        else:
            payload = request.get_json(silent=True)
            if payload is None or not isinstance(payload, dict):
                return jsonify({"error": "Invalid JSON request body; expected a JSON object."}), 400

        is_vs_computer = True
        if "vs_computer" in payload:
            if not isinstance(payload["vs_computer"], bool):
                return jsonify({"error": "Field 'vs_computer' must be a boolean."}), 400
            is_vs_computer = payload["vs_computer"]
        elif "opponent" in payload:
            opponent = str(payload["opponent"]).strip().lower()
            if opponent == "computer":
                is_vs_computer = True
            elif opponent in ("user", "player", "human"):
                is_vs_computer = False
            else:
                return jsonify({"error": "Field 'opponent' must be 'computer' or 'user'."}), 400

        creator_id: UUID = g.current_user_id
        game = self._game_service.create_game(creator_id=creator_id, is_vs_computer=is_vs_computer)
        return jsonify(GameMapper.to_web(game).to_dict()), 201

    def get_available_games(self) -> tuple[Response, int]:
        games = self._game_service.get_available_games()
        return jsonify([GameMapper.to_web(game).to_dict() for game in games]), 200

    def get_completed_games(self) -> tuple[Response, int]:
        user_id: UUID = g.current_user_id
        games = self._game_service.get_completed_games_by_user(user_id)
        return jsonify([GameMapper.to_web(game).to_dict() for game in games]), 200

    def get_leaderboard(self, raw_limit: str | None = None) -> tuple[Response, int]:
        limit_str = raw_limit
        if limit_str is None:
            limit_str = request.args.get("n") or request.args.get("limit")

        if limit_str is None:
            limit = DEFAULT_LEADERBOARD_LIMIT
        else:
            try:
                limit = int(limit_str)
            except (ValueError, TypeError):
                return jsonify({"error": "Parameter 'n' must be a positive integer."}), 400

        try:
            top_players = self._game_service.get_top_players(limit)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        return jsonify([LeaderboardMapper.to_web(entry).to_dict() for entry in top_players]), 200

    def join_game(self, game_id: str) -> tuple[Response, int]:
        parsed_id = self._parse_uuid(game_id)
        if parsed_id is None:
            return jsonify({"error": f"Invalid game UUID: '{game_id}'."}), 400

        user_id: UUID = g.current_user_id
        try:
            game = self._game_service.join_game(game_id=parsed_id, user_id=user_id)
        except LookupError as exc:
            return jsonify({"error": str(exc)}), 404
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        return jsonify(GameMapper.to_web(game).to_dict()), 200

    def get_game(self, game_id: str) -> tuple[Response, int]:
        parsed_id = self._parse_uuid(game_id)
        if parsed_id is None:
            return jsonify({"error": f"Invalid game UUID: '{game_id}'."}), 400

        game = self._game_service.get_game(parsed_id)
        if game is None:
            return jsonify({"error": "Game not found."}), 404

        return jsonify(GameMapper.to_web(game).to_dict()), 200

    def play_move(self, game_id: str) -> tuple[Response, int]:
        parsed_id = self._parse_uuid(game_id)
        if parsed_id is None:
            return jsonify({"error": f"Invalid game UUID: '{game_id}'."}), 400

        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({"error": "Invalid or missing JSON request body."}), 400

        try:
            board_dto = GameDTO.from_move_dict(payload, url_game_id=game_id)
            domain_board = GameBoardMapper.to_domain(board_dto)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        user_id: UUID = g.current_user_id
        try:
            updated_game = self._game_service.make_move(
                game_id=parsed_id,
                user_id=user_id,
                board=domain_board,
            )
        except LookupError as exc:
            return jsonify({"error": str(exc)}), 404
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        return jsonify(GameMapper.to_web(updated_game).to_dict()), 200

    @staticmethod
    def _parse_uuid(raw_id: str) -> UUID | None:
        try:
            return UUID(raw_id)
        except (ValueError, TypeError):
            return None
