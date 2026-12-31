from unittest.mock import patch, MagicMock
from app.services.categorization_service import CategorizationService


def test_missing_api_key_returns_unavailable(app):
    app.config["OPENROUTER_API_KEY"] = ""
    with app.app_context():
        svc = CategorizationService()
        assert svc.is_available() is False
        assert svc.suggest("anything") is None


def test_timeout_returns_error(app):
    app.config["OPENROUTER_API_KEY"] = "fake"
    app.config["AI_ENABLED"] = True
    with app.app_context():
        svc = CategorizationService()
        import requests as r
        with patch("app.services.categorization_service.requests.post",
                   side_effect=r.Timeout):
            res = svc.suggest("Rent")
            assert res and "timed out" in res["error"]


def test_invalid_json_returns_error(app):
    app.config["OPENROUTER_API_KEY"] = "fake"
    app.config["AI_ENABLED"] = True
    with app.app_context():
        svc = CategorizationService()
        fake = MagicMock()
        fake.ok = True
        fake.status_code = 200
        fake.json.return_value = {"choices": [{"message": {"content": "not json"}}]}
        with patch("app.services.categorization_service.requests.post", return_value=fake):
            res = svc.suggest("Rent")
            assert res and res["suggestion"] is None


def test_low_confidence_rejected(app):
    app.config["OPENROUTER_API_KEY"] = "fake"
    app.config["AI_ENABLED"] = True
    with app.app_context():
        from app.models import Category
        svc = CategorizationService()
        cat = Category.query.first()
        fake = MagicMock()
        fake.ok = True
        fake.status_code = 200
        import json
        fake.json.return_value = {"choices": [{"message": {"content": json.dumps({
            "suggested_type": "debit", "category": cat.name,
            "confidence": 0.2, "reason": "unknown"
        })}}]}
        with patch("app.services.categorization_service.requests.post", return_value=fake):
            res = svc.suggest("mystery")
            assert res and res["suggestion"] is None