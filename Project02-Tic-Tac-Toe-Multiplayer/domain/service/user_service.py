from __future__ import annotations

from uuid import UUID

from werkzeug.security import generate_password_hash

from datasource.repository.user_repository_interface import UserRepositoryInterface
from domain.model.user import User
from domain.service.user_service_interface import UserServiceInterface

MAX_LOGIN_LENGTH = 128


class UserAlreadyExistsError(ValueError):
    """Raised when attempting to register a login that already exists."""


class UserService(UserServiceInterface):
    """Concrete implementation of UserServiceInterface."""

    def __init__(self, repository: UserRepositoryInterface) -> None:
        self._repository = repository

    def create_user(self, login: str, password: str) -> User:
        clean_login = login.strip()
        if not clean_login:
            raise ValueError("Login must not be empty.")
        if len(clean_login) > MAX_LOGIN_LENGTH:
            raise ValueError(f"Login must not exceed {MAX_LOGIN_LENGTH} characters.")
        if ":" in clean_login:
            raise ValueError("Login must not contain ':'.")
        if not password:
            raise ValueError("Password must not be empty.")

        if self._repository.get_by_login(clean_login) is not None:
            raise UserAlreadyExistsError(f"User with login '{clean_login}' already exists.")

        hashed_password = generate_password_hash(password)
        user = User(login=clean_login, password=hashed_password)
        self._repository.save_user(user)
        return user

    def get_user_by_id(self, user_id: UUID) -> User | None:
        return self._repository.get_by_id(user_id)

    def get_user_by_login(self, login: str) -> User | None:
        return self._repository.get_by_login(login.strip())
