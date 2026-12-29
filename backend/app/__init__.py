"""Flask application factory for Wumpus World AI Lab."""

import os
from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO

from app.config import CONFIG_MAP
from app.db import database
from app.api.health_routes import health_bp
from app.api.game_routes import game_bp
from app.api.settings_routes import settings_bp
from app.api.algorithm_routes import algorithm_bp
from app.api.ai_routes import ai_bp
from app.api.analytics_routes import analytics_bp
from app.api.rl_routes import rl_bp
from app.api.history_routes import history_bp

socketio = SocketIO()


def create_app(config_name: str | None = None, config_overrides: dict | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    load_dotenv()

    env_name = config_name or os.environ.get("FLASK_ENV", "development")
    config_cls = CONFIG_MAP.get(env_name, CONFIG_MAP["default"])

    app = Flask(__name__)
    app.config.from_object(config_cls)
    if config_overrides:
        app.config.update(config_overrides)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    database.init_app(app)
    app.register_blueprint(health_bp)
    app.register_blueprint(game_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(algorithm_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(rl_bp)
    app.register_blueprint(history_bp)

    socketio.init_app(
        app,
        cors_allowed_origins=app.config["CORS_ORIGINS"],
        async_mode="threading",
    )

    return app
