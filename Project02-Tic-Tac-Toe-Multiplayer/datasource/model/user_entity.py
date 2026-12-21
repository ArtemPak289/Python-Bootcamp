from __future__ import annotations

from uuid import UUID

from sqlalchemy import String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from datasource.db import db


class UserEntity(db.Model):
    """SQLAlchemy ORM entity representing a persisted user."""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    login: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    password: Mapped[str] = mapped_column(String(256), nullable=False)

    def __repr__(self) -> str:
        return f"UserEntity(id={self.id!r}, login={self.login!r})"
