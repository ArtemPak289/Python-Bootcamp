from __future__ import annotations

from functools import wraps
from typing import Any, Callable
from uuid import UUID

from flask import Response, g, jsonify, make_response, request

from domain.service.auth_service_interface import AuthServiceInterface


class UserAuthenticator:
    """Authenticator protecting endpoints using HTTP Basic authorization."""

    def __init__(self, auth_service: AuthServiceInterface) -> None:
        self._auth_service = auth_service

    def authenticate(self) -> UUID:
        """Validate the current request's Authorization header and return the user UUID."""
        auth_header = request.headers.get("Authorization", "")
        return self._auth_service.authorize(auth_header)

    def require_auth(self, fn: Callable[..., Any]) -> Callable[..., Any]:
        """Decorator that enforces valid Basic authentication before executing a route."""

        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                user_id = self.authenticate()
            except PermissionError as exc:
                response: Response = make_response(jsonify({"error": str(exc)}), 401)
                response.headers["WWW-Authenticate"] = 'Basic realm="Tic-Tac-Toe"'
                return response

            g.current_user_id = user_id
            return fn(*args, **kwargs)

        return wrapper
