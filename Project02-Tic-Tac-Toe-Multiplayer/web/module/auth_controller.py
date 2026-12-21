from __future__ import annotations

from flask import Response, jsonify, make_response, request
from sqlalchemy.exc import IntegrityError

from domain.service.auth_service_interface import AuthServiceInterface
from domain.service.user_service import UserAlreadyExistsError
from web.model.sign_up_request import SignUpRequest


class AuthController:
    """Controller handling user registration and authorization endpoints."""

    def __init__(self, auth_service: AuthServiceInterface) -> None:
        self._auth_service = auth_service

    def register(self) -> tuple[Response, int]:
        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({"error": "Invalid or missing JSON request body."}), 400

        try:
            sign_up_request = SignUpRequest.from_dict(payload)
            success = self._auth_service.register(sign_up_request)
        except (UserAlreadyExistsError, IntegrityError) as exc:
            message = str(exc) if isinstance(exc, UserAlreadyExistsError) else "User already exists."
            return jsonify({"error": message}), 409
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        return jsonify({"success": success}), 201

    def login(self) -> tuple[Response, int] | Response:
        auth_header = request.headers.get("Authorization", "")
        try:
            user_id = self._auth_service.authorize(auth_header)
        except PermissionError as exc:
            response = make_response(jsonify({"error": str(exc)}), 401)
            response.headers["WWW-Authenticate"] = 'Basic realm="Tic-Tac-Toe"'
            return response

        return jsonify({"id": str(user_id)}), 200
