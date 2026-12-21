from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from werkzeug.security import check_password_hash

from datasource.repository.revoked_token_repository_interface import (
    RevokedTokenRepositoryInterface,
)
from domain.service.auth_service_interface import AuthServiceInterface
from domain.service.jwt_provider import JwtProvider
from domain.service.user_service_interface import UserServiceInterface
from web.model.jwt_response import JwtResponse

if TYPE_CHECKING:
    from web.model.jwt_request import JwtRequest
    from web.model.sign_up_request import SignUpRequest


class AuthService(AuthServiceInterface):
    """Authorization service handling registration, JWT issuance, and single-use refresh rotation."""

    def __init__(
        self,
        user_service: UserServiceInterface,
        jwt_provider: JwtProvider,
        revoked_token_repository: RevokedTokenRepositoryInterface,
    ) -> None:
        self._user_service = user_service
        self._jwt_provider = jwt_provider
        self._revoked_tokens = revoked_token_repository

    def register(self, sign_up_request: SignUpRequest) -> bool:
        self._user_service.create_user(
            login=sign_up_request.login,
            password=sign_up_request.password,
        )
        return True

    def authorize(self, jwt_request: JwtRequest) -> JwtResponse:
        user = self._user_service.get_user_by_login(jwt_request.login)
        if user is None or not check_password_hash(user.password, jwt_request.password):
            raise PermissionError("Invalid login or password.")

        access_token = self._jwt_provider.generate_access_token(user)
        refresh_token = self._jwt_provider.generate_refresh_token(user)
        return JwtResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )

    def refresh_access_token(self, refresh_token: str) -> JwtResponse:
        user_id, jti, _ = self._jwt_provider.validate_and_decode(
            refresh_token, expected_type="refresh"
        )
        if self._revoked_tokens.is_revoked(jti):
            raise PermissionError("Refresh token has been revoked.")

        user = self._user_service.get_user_by_id(user_id)
        if user is None:
            raise PermissionError("User not found.")

        new_access_token = self._jwt_provider.generate_access_token(user)
        return JwtResponse(
            access_token=new_access_token,
            refresh_token=refresh_token,
        )

    def refresh_refresh_token(
        self,
        refresh_token: str,
        expected_user_id: UUID | None = None,
    ) -> JwtResponse:
        user_id, jti, _ = self._jwt_provider.validate_and_decode(
            refresh_token, expected_type="refresh"
        )
        if expected_user_id is not None and user_id != expected_user_id:
            raise PermissionError("Refresh token subject does not match authenticated user.")
        if self._revoked_tokens.is_revoked(jti):
            raise PermissionError("Refresh token has been revoked.")

        user = self._user_service.get_user_by_id(user_id)
        if user is None:
            raise PermissionError("User not found.")

        # Revoke old refresh token (single-use rotation)
        self._revoked_tokens.revoke(jti)

        new_access_token = self._jwt_provider.generate_access_token(user)
        new_refresh_token = self._jwt_provider.generate_refresh_token(user)
        return JwtResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
        )
