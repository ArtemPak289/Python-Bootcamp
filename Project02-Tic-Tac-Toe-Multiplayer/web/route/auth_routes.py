from __future__ import annotations

from flask import Blueprint, Response, jsonify

from web.module.auth_controller import AuthController


def create_auth_blueprint(controller: AuthController) -> Blueprint:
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

    return auth_bp
