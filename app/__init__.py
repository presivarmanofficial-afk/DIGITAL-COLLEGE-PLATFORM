"""Flask Application Factory for the Digital College Platform."""

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template

from app.blueprints.admin import admin_bp
from app.blueprints.auth import auth_bp
from app.blueprints.public import public_bp
from app.blueprints.student import student_bp
from app.blueprints.teacher import teacher_bp
from app.cli import register_cli_commands
from app.config import CONFIG_MAP
from app.extensions import csrf, db, limiter, login_manager, migrate, socketio
from app.models.user import User

load_dotenv()


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure a Flask application instance."""
    resolved_env = config_name or os.environ.get("FLASK_ENV", "development")
    config_cls = CONFIG_MAP.get(resolved_env, CONFIG_MAP["development"])
    if hasattr(config_cls, "validate"):
        config_cls.validate()

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_cls)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    _register_extensions(app)
    _register_blueprints(app)
    _register_error_handlers(app)
    _register_security_headers(app)
    register_cli_commands(app)

    return app


def _register_extensions(app: Flask) -> None:
    db.init_app(app)
    # Import models so Alembic sees every table metadata without shadowing `app`
    from app import models as _models  # noqa: F401

    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    socketio.init_app(app, async_mode=app.config["SOCKETIO_ASYNC_MODE"])

    @login_manager.user_loader
    def load_user(user_id: str) -> User | None:
        try:
            user = db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None
        if not user or not user.is_active:
            return None
        return user


def _register_blueprints(app: Flask) -> None:
    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(teacher_bp)
    app.register_blueprint(student_bp)


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(403)
    def forbidden(_err):
        return (
            render_template(
                "errors/error.html",
                code=403,
                title="Access Restricted",
                message="You do not have permission to view this campus resource.",
            ),
            403,
        )

    @app.errorhandler(404)
    def not_found(_err):
        return (
            render_template(
                "errors/error.html",
                code=404,
                title="Page Not Found",
                message="The page you requested could not be located on this campus portal.",
            ),
            404,
        )

    @app.errorhandler(429)
    def rate_limited(_err):
        return (
            render_template(
                "errors/error.html",
                code=429,
                title="Too Many Requests",
                message="For your account security, please wait a moment before trying again.",
            ),
            429,
        )

    @app.errorhandler(500)
    def server_error(_err):
        db.session.rollback()
        return (
            render_template(
                "errors/error.html",
                code=500,
                title="Unexpected Service Error",
                message="Something went wrong while processing your request. Please try again shortly.",
            ),
            500,
        )


def _register_security_headers(app: Flask) -> None:
    @app.after_request
    def apply_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response
