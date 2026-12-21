from __future__ import annotations

import os
import sys
from pathlib import Path

from flask import Flask

_SRC_DIR = str(Path(__file__).resolve().parent)
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from datasource.db import db  # noqa: E402
from datasource.model.game_entity import GameEntity  # noqa: E402, F401
from datasource.model.user_entity import UserEntity  # noqa: E402, F401
from di.container import Container  # noqa: E402
from web.route.auth_routes import create_auth_blueprint  # noqa: E402
from web.route.game_routes import create_game_blueprint  # noqa: E402
from web.route.user_routes import create_user_blueprint  # noqa: E402

DEFAULT_DATABASE_URL = "postgresql+psycopg2://localhost:5432/tictactoe"


def create_app(
    container: Container | None = None,
    database_uri: str | None = None,
) -> Flask:
    """Create and configure the Flask application with PostgreSQL/SQLAlchemy."""
    di_container = container if container is not None else Container()

    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        database_uri
        if database_uri is not None
        else os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    with app.app_context():
        db.create_all()

    app.register_blueprint(create_auth_blueprint(di_container.auth_controller))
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
