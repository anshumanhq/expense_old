from pathlib import Path
from flask import Flask, jsonify, render_template, request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from .config import Config
from .extensions import db, migrate, csrf


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    secret_key = app.config.get("SECRET_KEY")
    if app.config.get("APP_ENV") == "production" and (
        not isinstance(secret_key, str)
        or len(secret_key) < 32
        or secret_key == "dev-insecure-key-change-me"
    ):
        raise RuntimeError("Set a unique SECRET_KEY of at least 32 characters in production.")
    Path(app.config["INSTANCE_DIR"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    from . import models  # noqa: F401

    from .routes.dashboard import bp as dashboard_bp
    from .routes.transactions import bp as tx_bp
    from .routes.analytics import bp as analytics_bp
    from .routes.categories import bp as categories_bp
    from .routes.budgets import bp as budgets_bp
    from .routes.exports import bp as exports_bp
    from .routes.settings import bp as settings_bp
    from .routes.api import bp as api_bp
    from .routes.goals import bp as goals_bp
    from .routes.projects import bp as projects_bp
    from .routes.tasks import bp as tasks_bp
    from .routes.journal import bp as journal_bp
    from .routes.ideas import bp as ideas_bp
    from .routes.academics import bp as academics_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(tx_bp, url_prefix="/transactions")
    app.register_blueprint(analytics_bp, url_prefix="/analytics")
    app.register_blueprint(categories_bp, url_prefix="/categories")
    app.register_blueprint(budgets_bp, url_prefix="/budgets")
    app.register_blueprint(exports_bp, url_prefix="/io")
    app.register_blueprint(settings_bp, url_prefix="/settings")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(goals_bp, url_prefix="/goals")
    app.register_blueprint(projects_bp, url_prefix="/projects")
    app.register_blueprint(tasks_bp, url_prefix="/tasks")
    app.register_blueprint(journal_bp, url_prefix="/journal")
    app.register_blueprint(ideas_bp, url_prefix="/ideas")
    app.register_blueprint(academics_bp, url_prefix="/academics")

    from .utils.money import format_inr
    app.jinja_env.filters["inr"] = format_inr

    @app.get("/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Health check database query failed.")
            return jsonify({"status": "unhealthy"}), 503
        return jsonify({"status": "ok"})

    if app.config.get("AUTO_CREATE_SCHEMA"):
        with app.app_context():
            db.create_all()
            from .services.categorization_service import seed_default_categories
            seed_default_categories()

    @app.cli.command("seed-default-categories")
    def seed_default_categories_command():
        from .services.categorization_service import seed_default_categories
        seed_default_categories()

    @app.errorhandler(404)
    def not_found(_error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Not found"}), 404
        return render_template("error.html", code=404, message="Page not found"), 404

    @app.errorhandler(500)
    def server_error(error):
        app.logger.error(
            "Unhandled application error.",
            exc_info=(type(error), error, error.__traceback__),
        )
        if request.path.startswith("/api/") or request.endpoint == "analytics.ask":
            return jsonify({"error": "Internal server error"}), 500
        return render_template("error.html", code=500, message="Internal error"), 500

    return app