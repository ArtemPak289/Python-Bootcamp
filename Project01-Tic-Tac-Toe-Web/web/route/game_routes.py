from __future__ import annotations

from flask import Blueprint, Response, jsonify

from web.module.game_controller import GameController


def create_game_blueprint(controller: GameController) -> Blueprint:
    """Create and configure the Flask Blueprint for game endpoints."""
    game_bp = Blueprint("game", __name__)

    @game_bp.route("/health", methods=["GET"])
    def health() -> tuple[Response, int]:
        return jsonify({"status": "ok"}), 200

    @game_bp.route("/game/<game_id>", methods=["POST"])
    def post_game_move(game_id: str) -> tuple[Response, int]:
        return controller.play_move(game_id)

    return game_bp
