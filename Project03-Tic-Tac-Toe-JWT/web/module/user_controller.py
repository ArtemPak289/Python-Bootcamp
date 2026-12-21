from __future__ import annotations

from uuid import UUID

from flask import Response, g, jsonify

from domain.service.user_service_interface import UserServiceInterface
from web.mapper.user_mapper import UserMapper


class UserController:
    """Controller handling HTTP requests for user information."""

    def __init__(self, user_service: UserServiceInterface) -> None:
        self._user_service = user_service

    def get_current_user(self) -> tuple[Response, int]:
        user_id: UUID = g.current_user_id
        user = self._user_service.get_user_by_id(user_id)
        if user is None:
            return jsonify({"error": "User not found."}), 404

        return jsonify(UserMapper.to_web(user).to_dict()), 200

    def get_user(self, user_id: str) -> tuple[Response, int]:
        try:
            parsed_id = UUID(user_id)
        except (ValueError, TypeError):
            return jsonify({"error": f"Invalid user UUID: '{user_id}'."}), 400

        user = self._user_service.get_user_by_id(parsed_id)
        if user is None:
            return jsonify({"error": "User not found."}), 404

        return jsonify(UserMapper.to_web(user).to_dict()), 200
