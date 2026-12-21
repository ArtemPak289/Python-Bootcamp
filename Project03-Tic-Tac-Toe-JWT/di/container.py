from __future__ import annotations

from datasource.repository.game_repository import GameRepository
from datasource.repository.game_repository_interface import GameRepositoryInterface
from datasource.repository.revoked_token_repository import RevokedTokenRepository
from datasource.repository.revoked_token_repository_interface import (
    RevokedTokenRepositoryInterface,
)
from datasource.repository.user_repository import UserRepository
from datasource.repository.user_repository_interface import UserRepositoryInterface
from domain.service.auth_service import AuthService
from domain.service.auth_service_interface import AuthServiceInterface
from domain.service.game_service import GameService
from domain.service.game_service_interface import GameServiceInterface
from domain.service.jwt_provider import JwtProvider
from domain.service.user_service import UserService
from domain.service.user_service_interface import UserServiceInterface
from web.module.auth_controller import AuthController
from web.module.game_controller import GameController
from web.module.user_authenticator import UserAuthenticator
from web.module.user_controller import UserController


class Container:
    """Dependency Injection container defining the application dependency graph."""

    def __init__(self) -> None:
        self._game_repository: GameRepositoryInterface = GameRepository()
        self._user_repository: UserRepositoryInterface = UserRepository()
        self._revoked_token_repository: RevokedTokenRepositoryInterface = RevokedTokenRepository()

        self._jwt_provider: JwtProvider = JwtProvider()
        self._game_service: GameServiceInterface = GameService(self._game_repository)
        self._user_service: UserServiceInterface = UserService(self._user_repository)
        self._auth_service: AuthServiceInterface = AuthService(
            self._user_service,
            self._jwt_provider,
            self._revoked_token_repository,
        )

        self._user_authenticator: UserAuthenticator = UserAuthenticator(self._jwt_provider)
        self._auth_controller: AuthController = AuthController(self._auth_service)
        self._user_controller: UserController = UserController(self._user_service)
        self._game_controller: GameController = GameController(self._game_service)

    @property
    def game_repository(self) -> GameRepositoryInterface:
        return self._game_repository

    @property
    def user_repository(self) -> UserRepositoryInterface:
        return self._user_repository

    @property
    def revoked_token_repository(self) -> RevokedTokenRepositoryInterface:
        return self._revoked_token_repository

    @property
    def jwt_provider(self) -> JwtProvider:
        return self._jwt_provider

    @property
    def game_service(self) -> GameServiceInterface:
        return self._game_service

    @property
    def user_service(self) -> UserServiceInterface:
        return self._user_service

    @property
    def auth_service(self) -> AuthServiceInterface:
        return self._auth_service

    @property
    def user_authenticator(self) -> UserAuthenticator:
        return self._user_authenticator

    @property
    def auth_controller(self) -> AuthController:
        return self._auth_controller

    @property
    def user_controller(self) -> UserController:
        return self._user_controller

    @property
    def game_controller(self) -> GameController:
        return self._game_controller
