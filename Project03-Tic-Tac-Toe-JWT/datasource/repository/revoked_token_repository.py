from __future__ import annotations

from sqlalchemy.exc import IntegrityError

from datasource.db import db
from datasource.model.revoked_token_entity import RevokedTokenEntity
from datasource.repository.revoked_token_repository_interface import (
    RevokedTokenRepositoryInterface,
)


class RevokedTokenRepository(RevokedTokenRepositoryInterface):
    """SQLAlchemy-backed repository for single-use refresh token revocation."""

    def is_revoked(self, jti: str) -> bool:
        return db.session.get(RevokedTokenEntity, jti) is not None

    def revoke(self, jti: str) -> None:
        if self.is_revoked(jti):
            return
        db.session.add(RevokedTokenEntity(jti=jti))
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
