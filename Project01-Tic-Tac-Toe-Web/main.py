from __future__ import annotations

import os
import sys
from pathlib import Path

from flask import Flask

_SRC_DIR = str(Path(__file__).resolve().parent)
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from di.container import Container  # noqa: E402
from web.route.game_routes import create_game_blueprint  # noqa: E402


def create_app(container: Container | None = None) -> Flask:
    """Create and configure the Flask application."""
    di_container = container if container is not None else Container()
    app = Flask(__name__)
    app.register_blueprint(create_game_blueprint(di_container.game_controller))
    return app


if __name__ == "__main__":
    application = create_app()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    application.run(host=host, port=port)
