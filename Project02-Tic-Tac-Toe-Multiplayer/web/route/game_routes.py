from __future__ import annotations

from flask import Blueprint, Response

from web.module.game_controller import GameController
from web.module.user_authenticator import UserAuthenticator


def create_game_blueprint(
    controller: GameController,
    authenticator: UserAuthenticator,
) -> Blueprint:
    """Create and configure the Flask Blueprint for game endpoints."""
    game_bp = Blueprint("game", __name__)

    @game_bp.route("/game", methods=["POST"])
    @authenticator.require_auth
    def create_game() -> tuple[Response, int]:
        return controller.create_game()

    @game_bp.route("/games", methods=["GET"])
    @authenticator.require_auth
    def get_available_games() -> tuple[Response, int]:
        return controller.get_available_games()

    @game_bp.route("/game/<game_id>/join", methods=["POST"])
    @authenticator.require_auth
    def join_game(game_id: str) -> tuple[Response, int]:
        return controller.join_game(game_id)

    @game_bp.route("/game/<game_id>", methods=["GET"])
    @authenticator.require_auth
    def get_game(game_id: str) -> tuple[Response, int]:
        return controller.get_game(game_id)

    @game_bp.route("/game/<game_id>", methods=["POST"])
    @authenticator.require_auth
    def post_game_move(game_id: str) -> tuple[Response, int]:
        return controller.play_move(game_id)

    return game_bp
