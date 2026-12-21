from __future__ import annotations

from flask import Response, jsonify, request

from domain.service.game_service_interface import GameServiceInterface
from web.mapper.game_mapper import GameMapper
from web.model.game_dto import GameDTO


class GameController:
    """Controller handling HTTP requests for Tic-Tac-Toe games."""

    def __init__(self, game_service: GameServiceInterface) -> None:
        self._game_service = game_service

    def play_move(self, game_id: str) -> tuple[Response, int]:
        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({"error": "Invalid or missing JSON request body."}), 400

        try:
            game_dto = GameDTO.from_dict(payload, url_game_id=game_id)
            domain_game = GameMapper.to_domain(game_dto)
            updated_game = self._game_service.get_next_move(domain_game)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        game_over = self._game_service.is_game_over(updated_game)
        winner = self._game_service.get_winner(updated_game)
        response_dto = GameMapper.to_web(
            updated_game,
            game_over=game_over,
            winner=winner,
        )
        return jsonify(response_dto.to_dict()), 200
