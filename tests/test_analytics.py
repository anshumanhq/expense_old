from datetime import date
from app.services.filter_service import parse_filters, build_transaction_query
from app.services import accounting_service
from tests.conftest import make_tx


def test_category_breakdown(app):
    make_tx(app, date(2026, 10, 5), 500, "debit", category="Food and Groceries")
    make_tx(app, date(2026, 10, 6), 700, "debit", category="Food and Groceries")
    make_tx(app, date(2026, 10, 7), 300, "debit", category="Transport and Travel")
    with app.app_context():
        f = parse_filters({"period": "specific_month", "year": 2026, "month": 10})
        q, _, _ = build_transaction_query(f)
        breakdown = accounting_service.category_breakdown(q)
        by_name = {r["name"]: r for r in breakdown}
        assert by_name["Food and Groceries"]["total_paise"] == 120000
        assert by_name["Transport and Travel"]["total_paise"] == 30000
        assert by_name["Food and Groceries"]["count"] == 2


def test_avg_expense(app):
    make_tx(app, date(2026, 10, 5), 300, "debit")
    make_tx(app, date(2026, 10, 6), 700, "debit")
    with app.app_context():
        t = accounting_service.totals()
        assert t["avg_expense_paise"] == 50000