"""Interfaces the domain needs from the outside (dependency inversion).

datalayer implements these, domain only knows the protocol.
"""

from typing import Protocol, Optional


class SaveRepo(Protocol):
    def load(self) -> Optional[dict]: ...

    def save(self, state: dict) -> None: ...

    def clear(self) -> None: ...

    def exists(self) -> bool: ...


class StatsRepo(Protocol):
    def add(self, record: dict) -> None: ...

    def top(self, limit: int = 25) -> list: ...
