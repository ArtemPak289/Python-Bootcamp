from __future__ import annotations

from typing import Any
from uuid import UUID

from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError

from domain.model.user import User


class JwtProvider:
    """Provider responsible for generating, validating, and parsing JWT tokens."""

    def generate_access_token(self, user: User) -> str:
        """Generate an access token containing the user's UUID."""
        user_uuid = str(user.id)
        return create_access_token(
            identity=user_uuid,
            additional_claims={"uuid": user_uuid},
        )

    def generate_refresh_token(self, user: User) -> str:
        """Generate a refresh token containing the user's UUID."""
        user_uuid = str(user.id)
        return create_refresh_token(
            identity=user_uuid,
            additional_claims={"uuid": user_uuid},
        )

    def validate_and_decode(self, token: str, expected_type: str) -> tuple[UUID, str, dict[str, Any]]:
        """Decode and validate a JWT once, returning (user_uuid, jti, claims)."""
        if not token or not isinstance(token, str):
            raise PermissionError("Missing or invalid token.")

        try:
            decoded = decode_token(token)
        except (JWTExtendedException, PyJWTError, ValueError, TypeError) as exc:
            raise PermissionError("Invalid or expired token.") from exc

        if decoded.get("type") != expected_type:
            raise PermissionError(f"Expected a {expected_type} token.")

        raw_uuid = decoded.get("uuid") or decoded.get("sub")
        if not isinstance(raw_uuid, str):
            raise PermissionError("Token does not contain a valid user UUID.")

        try:
            user_uuid = UUID(raw_uuid)
        except (ValueError, TypeError) as exc:
            raise PermissionError("Token contains a malformed user UUID.") from exc

        jti = decoded.get("jti")
        if not isinstance(jti, str) or not jti:
            raise PermissionError("Token does not contain a valid JTI.")

        return user_uuid, jti, decoded

    def validate_access_token(self, token: str) -> bool:
        """Validate that the given token is a valid, non-expired access token."""
        try:
            self.validate_and_decode(token, expected_type="access")
            return True
        except PermissionError:
            return False

    def validate_refresh_token(self, token: str) -> bool:
        """Validate that the given token is a valid, non-expired refresh token."""
        try:
            self.validate_and_decode(token, expected_type="refresh")
            return True
        except PermissionError:
            return False

    def get_uuid_from_token(self, token: str) -> UUID:
        """Extract and return the user UUID stored in the given JWT token."""
        if not token or not isinstance(token, str):
            raise PermissionError("Missing or invalid token.")

        try:
            decoded = decode_token(token)
        except (JWTExtendedException, PyJWTError, ValueError, TypeError) as exc:
            raise PermissionError("Invalid or expired token.") from exc

        raw_uuid = decoded.get("uuid") or decoded.get("sub")
        if not isinstance(raw_uuid, str):
            raise PermissionError("Token does not contain a valid user UUID.")

        try:
            return UUID(raw_uuid)
        except (ValueError, TypeError) as exc:
            raise PermissionError("Token contains a malformed user UUID.") from exc
