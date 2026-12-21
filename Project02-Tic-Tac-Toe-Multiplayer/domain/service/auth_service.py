from __future__ import annotations

import base64
import binascii
from typing import TYPE_CHECKING
from uuid import UUID

from werkzeug.security import check_password_hash

from domain.service.auth_service_interface import AuthServiceInterface
from domain.service.user_service_interface import UserServiceInterface

if TYPE_CHECKING:
    from web.model.sign_up_request import SignUpRequest


class AuthService(AuthServiceInterface):
    """Authorization service handling registration and HTTP Basic authorization."""

    def __init__(self, user_service: UserServiceInterface) -> None:
        self._user_service = user_service

    def register(self, sign_up_request: SignUpRequest) -> bool:
        self._user_service.create_user(
            login=sign_up_request.login,
            password=sign_up_request.password,
        )
        return True

    def authorize(self, auth_header: str) -> UUID:
        login, password = self._decode_basic_header(auth_header)
        user = self._user_service.get_user_by_login(login)
        if user is None or not check_password_hash(user.password, password):
            raise PermissionError("Invalid login or password.")
        return user.id

    @staticmethod
    def _decode_basic_header(auth_header: str) -> tuple[str, str]:
        if not auth_header or not isinstance(auth_header, str):
            raise PermissionError("Missing Authorization header.")

        header = auth_header.strip()
        if not header.lower().startswith("basic "):
            raise PermissionError("Authorization header must use the Basic scheme.")

        encoded = header[6:].strip()
        if not encoded:
            raise PermissionError("Empty Authorization credentials.")

        try:
            decoded_bytes = base64.b64decode(encoded, validate=True)
            decoded = decoded_bytes.decode("utf-8")
        except (binascii.Error, UnicodeDecodeError) as exc:
            raise PermissionError("Invalid Base64 Authorization header.") from exc

        if ":" not in decoded:
            raise PermissionError("Authorization credentials must be in 'login:password' format.")

        login, password = decoded.split(":", 1)
        if not login or not password:
            raise PermissionError("Login and password must not be empty.")

        return login, password
