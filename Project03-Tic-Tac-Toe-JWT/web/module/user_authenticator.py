from __future__ import annotations

from functools import wraps
from typing import Any, Callable
from uuid import UUID

from flask import Response, g, jsonify, make_response, request

from domain.service.jwt_provider import JwtProvider


class UserAuthenticator:
    """Authenticator protecting endpoints using strict JWT Bearer authorization."""

    def __init__(self, jwt_provider: JwtProvider) -> None:
        self._jwt_provider = jwt_provider

    def extract_bearer_token(self) -> str:
        """Retrieve the JWT accessToken from the 'Authorization: Bearer {accessToken}' header."""
        auth_header = request.headers.get("Authorization", "")
        if not auth_header or not isinstance(auth_header, str):
            raise PermissionError("Missing Authorization header.")

        parts = auth_header.strip().split(" ", 1)
        if len(parts) != 2 or parts[0] != "Bearer" or not parts[1].strip():
            raise PermissionError("Authorization header must be in 'Bearer {accessToken}' format.")

        return parts[1].strip()

    def authenticate(self) -> UUID:
        """Validate the Bearer accessToken once via JwtProvider and bind user UUID to g."""
        token = self.extract_bearer_token()
        user_id, _jti, _claims = self._jwt_provider.validate_and_decode(
            token, expected_type="access"
        )
        g.current_user_id = user_id
        g.access_token = token
        return user_id

    def require_auth(self, fn: Callable[..., Any]) -> Callable[..., Any]:
        """Decorator that enforces valid Bearer JWT authentication before executing a route."""

        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                self.authenticate()
            except PermissionError as exc:
                response: Response = make_response(jsonify({"error": str(exc)}), 401)
                response.headers["WWW-Authenticate"] = 'Bearer realm="Tic-Tac-Toe"'
                return response

            return fn(*args, **kwargs)

        return wrapper
