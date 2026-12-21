from __future__ import annotations

import logging
import os
import sys
from datetime import timedelta
from pathlib import Path

from flask import Flask
from flask_jwt_extended import JWTManager

_SRC_DIR = str(Path(__file__).resolve().parent)
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from datasource.db import db  # noqa: E402
from datasource.model.game_entity import GameEntity  # noqa: E402, F401
from datasource.model.revoked_token_entity import RevokedTokenEntity  # noqa: E402, F401
from datasource.model.user_entity import UserEntity  # noqa: E402, F401
from di.container import Container  # noqa: E402
from web.route.auth_routes import create_auth_blueprint  # noqa: E402
from web.route.game_routes import create_game_blueprint  # noqa: E402
from web.route.user_routes import create_user_blueprint  # noqa: E402

logger = logging.getLogger(__name__)

DEFAULT_DATABASE_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/tictactoe"
_DEV_JWT_FALLBACK_SECRET = "dev-only-insecure-secret-change-via-JWT_SECRET_KEY"


def create_app(
    container: Container | None = None,
    database_uri: str | None = None,
    jwt_secret_key: str | None = None,
) -> Flask:
    """Create and configure the Flask application with PostgreSQL/SQLAlchemy and JWT."""
    di_container = container if container is not None else Container()

    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        database_uri
        if database_uri is not None
        else os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    resolved_secret = jwt_secret_key or os.environ.get("JWT_SECRET_KEY")
    if not resolved_secret:
        logger.warning(
            "JWT_SECRET_KEY is not set; using insecure development fallback key. "
            "Set JWT_SECRET_KEY in production."
        )
        resolved_secret = _DEV_JWT_FALLBACK_SECRET

    app.config["JWT_SECRET_KEY"] = resolved_secret
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=15)
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=30)

    db.init_app(app)
    JWTManager(app)

    with app.app_context():
        db.create_all()

    app.register_blueprint(
        create_auth_blueprint(
            di_container.auth_controller,
            di_container.user_authenticator,
        )
    )
    app.register_blueprint(
        create_user_blueprint(
            di_container.user_controller,
            di_container.user_authenticator,
        )
    )
    app.register_blueprint(
        create_game_blueprint(
            di_container.game_controller,
            di_container.user_authenticator,
        )
    )
    return app


if __name__ == "__main__":
    application = create_app()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    application.run(host=host, port=port)
