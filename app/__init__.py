"""Application factory for the Student Management System."""

import os
from pathlib import Path
from secrets import token_hex

from dotenv import load_dotenv
from flask import Flask

from config import CONFIGURATIONS

from .extensions import csrf, db, login_manager, migrate
from .main import main_bp


def create_app(config_name=None):
    """Create a Flask application using the selected environment profile."""
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    config_name = config_name or os.getenv("APP_CONFIG", "development")
    if config_name not in CONFIGURATIONS:
        raise ValueError(
            f"Unknown APP_CONFIG {config_name!r}. Choose development, testing, or production."
        )

    app = Flask(__name__)
    app.config.from_object(CONFIGURATIONS[config_name])

    if config_name == "testing":
        app.config["SECRET_KEY"] = token_hex(32)
    else:
        app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
        database_url = os.getenv("DATABASE_URL")
        if database_url:
            app.config["SQLALCHEMY_DATABASE_URI"] = database_url

        if config_name == "production" and (
            not app.config["SECRET_KEY"] or not database_url
        ):
            raise RuntimeError("Production requires SECRET_KEY and DATABASE_URL.")

        if not app.config["SECRET_KEY"]:
            app.config["SECRET_KEY"] = token_hex(32)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    app.register_blueprint(main_bp)
    return app
