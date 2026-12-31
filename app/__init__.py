import os
from pathlib import Path
from flask import Flask, render_template
from .config import Config
from .extensions import db, migrate, csrf


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    Path(app.config["INSTANCE_DIR"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    from .models import transaction, category, budget, settings  # noqa

    from .routes.dashboard import bp as dashboard_bp
    from .routes.transactions import bp as tx_bp
    from .routes.analytics import bp as analytics_bp
    from .routes.categories import bp as categories_bp
    from .routes.budgets import bp as budgets_bp
    from .routes.exports import bp as exports_bp
    from .routes.settings import bp as settings_bp
    from .routes.api import bp as api_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(tx_bp, url_prefix="/transactions")
    app.register_blueprint(analytics_bp, url_prefix="/analytics")
    app.register_blueprint(categories_bp, url_prefix="/categories")
    app.register_blueprint(budgets_bp, url_prefix="/budgets")
    app.register_blueprint(exports_bp, url_prefix="/io")
    app.register_blueprint(settings_bp, url_prefix="/settings")
    app.register_blueprint(api_bp, url_prefix="/api")

    from .utils.money import format_inr
    app.jinja_env.filters["inr"] = format_inr

    with app.app_context():
        db.create_all()
        from .services.categorization_service import seed_default_categories
        seed_default_categories()

    @app.errorhandler(404)
    def not_found(_):
        return render_template("error.html", code=404, message="Page not found"), 404

    @app.errorhandler(500)
    def server_error(_):
        return render_template("error.html", code=500, message="Internal error"), 500

    return app