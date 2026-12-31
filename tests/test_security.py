def test_csrf_required_on_post(app):
    app.config["WTF_CSRF_ENABLED"] = True
    client = app.test_client()
    r = client.post("/transactions/new", data={"date": "2026-10-05"})
    assert r.status_code == 400


def test_404_page(app):
    client = app.test_client()
    r = client.get("/nonexistent")
    assert r.status_code == 404


def test_api_totals_returns_error_on_bad_filter(app):
    client = app.test_client()
    r = client.get("/api/totals?min_amount=500&max_amount=100&period=this_month")
    assert r.status_code == 400


def test_production_requires_a_non_default_secret_key():
    import pytest
    from app import create_app
    from app.config import Config

    class ProductionConfig(Config):
        APP_ENV = "production"
        SECRET_KEY = "short"

    with pytest.raises(RuntimeError, match="unique SECRET_KEY"):
        create_app(ProductionConfig)


def test_health_endpoint_checks_database(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_production_app_does_not_create_schema_implicitly(tmp_path):
    from sqlalchemy import inspect
    from app import create_app
    from app.config import TestingConfig
    from app.extensions import db

    class ProductionTestingConfig(TestingConfig):
        APP_ENV = "production"
        AUTO_CREATE_SCHEMA = False
        SECRET_KEY = "test-only-production-secret-key-for-tests"
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{tmp_path / 'production.db'}"

    app = create_app(ProductionTestingConfig)
    with app.app_context():
        assert inspect(db.engine).get_table_names() == []


def test_api_not_found_returns_json(client):
    response = client.get("/api/not-a-route")
    assert response.status_code == 404
    assert response.is_json
    assert response.get_json() == {"error": "Not found"}