"""Flask application factory."""

from flask import Flask, flash, redirect, url_for

from app.config import Config
from app.db import init_db
from app.routes import main_bp


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    app.register_blueprint(main_bp)

    with app.app_context():
        init_db()

    @app.errorhandler(404)
    def not_found(_error):
        flash("The requested page was not found.", "error")
        return redirect(url_for("main.index"))

    @app.errorhandler(500)
    def internal_error(_error):
        flash("An unexpected server error occurred.", "error")
        return redirect(url_for("main.index"))

    return app
