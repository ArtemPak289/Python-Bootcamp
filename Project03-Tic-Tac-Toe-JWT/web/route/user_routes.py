from __future__ import annotations

from flask import Blueprint, Response

from web.module.user_authenticator import UserAuthenticator
from web.module.user_controller import UserController


def create_user_blueprint(
    controller: UserController,
    authenticator: UserAuthenticator,
) -> Blueprint:
    """Create and configure the Flask Blueprint for user endpoints."""
    user_bp = Blueprint("user", __name__)

    @user_bp.route("/user", methods=["GET"])
    @user_bp.route("/user/me", methods=["GET"])
    @authenticator.require_auth
    def get_current_user() -> tuple[Response, int]:
        return controller.get_current_user()

    @user_bp.route("/user/<user_id>", methods=["GET"])
    @authenticator.require_auth
    def get_user(user_id: str) -> tuple[Response, int]:
        return controller.get_user(user_id)

    return user_bp
