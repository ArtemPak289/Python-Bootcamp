from __future__ import annotations

from threading import Lock

from datasource.repository.game_repository import GameRepository
from datasource.repository.game_repository_interface import GameRepositoryInterface
from datasource.repository.game_storage import GameStorage
from domain.service.game_service import GameService
from domain.service.game_service_interface import GameServiceInterface
from web.module.game_controller import GameController


class Container:
    """Dependency Injection container defining the application dependency graph."""

    _storage_lock = Lock()
    _storage_singleton: GameStorage | None = None

    def __init__(self) -> None:
        self._storage: GameStorage = self._get_or_create_storage()
        self._game_repository: GameRepositoryInterface = GameRepository(self._storage)
        self._game_service: GameServiceInterface = GameService(self._game_repository)
        self._game_controller: GameController = GameController(self._game_service)

    @classmethod
    def _get_or_create_storage(cls) -> GameStorage:
        if cls._storage_singleton is None:
            with cls._storage_lock:
                if cls._storage_singleton is None:
                    cls._storage_singleton = GameStorage()
        return cls._storage_singleton

    @classmethod
    def reset_storage(cls) -> None:
        """Reset the singleton storage instance (useful for tests)."""
        with cls._storage_lock:
            cls._storage_singleton = None

    @property
    def storage(self) -> GameStorage:
        return self._storage

    @property
    def game_repository(self) -> GameRepositoryInterface:
        return self._game_repository

    @property
    def game_service(self) -> GameServiceInterface:
        return self._game_service

    @property
    def game_controller(self) -> GameController:
        return self._game_controller
