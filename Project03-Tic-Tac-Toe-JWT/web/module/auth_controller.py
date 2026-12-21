from __future__ import annotations

from uuid import UUID

from flask import Response, g, jsonify, request
from sqlalchemy.exc import IntegrityError

from domain.service.auth_service_interface import AuthServiceInterface
from domain.service.user_service import UserAlreadyExistsError
from web.model.jwt_request import JwtRequest
from web.model.refresh_jwt_request import RefreshJwtRequest
from web.model.sign_up_request import SignUpRequest


class AuthController:
    """Controller handling user registration, JWT authorization, and token refresh endpoints."""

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

    def login(self) -> tuple[Response, int]:
        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({"error": "Invalid or missing JSON request body."}), 400

        try:
            jwt_request = JwtRequest.from_dict(payload)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        try:
            jwt_response = self._auth_service.authorize(jwt_request)
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 401

        return jsonify(jwt_response.to_dict()), 200

    def refresh_access_token(self) -> tuple[Response, int]:
        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({"error": "Invalid or missing JSON request body."}), 400

        try:
            refresh_request = RefreshJwtRequest.from_dict(payload)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        try:
            jwt_response = self._auth_service.refresh_access_token(refresh_request.refreshToken)
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 401

        return jsonify(jwt_response.to_dict()), 200

    def refresh_refresh_token(self) -> tuple[Response, int]:
        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({"error": "Invalid or missing JSON request body."}), 400

        try:
            refresh_request = RefreshJwtRequest.from_dict(payload)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        current_user_id: UUID = g.current_user_id
        try:
            jwt_response = self._auth_service.refresh_refresh_token(
                refresh_request.refreshToken,
                expected_user_id=current_user_id,
            )
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 401

        return jsonify(jwt_response.to_dict()), 200
