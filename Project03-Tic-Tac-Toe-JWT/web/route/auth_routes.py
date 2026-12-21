from __future__ import annotations

from flask import Blueprint, Response, jsonify

from web.module.auth_controller import AuthController
from web.module.user_authenticator import UserAuthenticator


def create_auth_blueprint(
    controller: AuthController,
    authenticator: UserAuthenticator,
) -> Blueprint:
    """Create and configure the Flask Blueprint for authentication endpoints."""
    auth_bp = Blueprint("auth", __name__)

    @auth_bp.route("/health", methods=["GET"])
    def health() -> tuple[Response, int]:
        return jsonify({"status": "ok"}), 200

    @auth_bp.route("/auth/register", methods=["POST"])
    def register() -> tuple[Response, int]:
        return controller.register()

    @auth_bp.route("/auth/login", methods=["POST"])
    def login() -> tuple[Response, int]:
        return controller.login()

    @auth_bp.route("/auth/token", methods=["POST"])
    def refresh_access_token() -> tuple[Response, int]:
        return controller.refresh_access_token()

    @auth_bp.route("/auth/refresh", methods=["POST"])
    @authenticator.require_auth
    def refresh_refresh_token() -> tuple[Response, int]:
        return controller.refresh_refresh_token()

    return auth_bp
