from datetime import date
import pytest
from app.services.filter_service import parse_filters, build_transaction_query
from app.services import accounting_service
from tests.conftest import make_tx


def test_october_2026_boundaries(app):
    make_tx(app, date(2026, 9, 30), 100, "debit", "out")
    make_tx(app, date(2026, 10, 1), 200, "debit", "in-start")
    make_tx(app, date(2026, 10, 15), 300, "debit", "in-mid")
    make_tx(app, date(2026, 10, 31), 400, "debit", "in-end")
    make_tx(app, date(2026, 11, 1), 500, "debit", "out-after")

    with app.app_context():
        f = parse_filters({"period": "specific_month", "year": 2026, "month": 10,
                           "type": "all", "min_amount": 0, "max_amount": 5000})
        q, start, end = build_transaction_query(f)
        assert start == date(2026, 10, 1)
        assert end == date(2026, 11, 1)
        t = accounting_service.totals(q)
        assert t["expense_paise"] == 200_00 + 300_00 + 400_00


def test_amount_inclusive(app):
    make_tx(app, date(2026, 10, 5), 0.00, "debit")
    make_tx(app, date(2026, 10, 6), 50.00, "debit")
    make_tx(app, date(2026, 10, 7), 100.00, "debit")
    with app.app_context():
        f = parse_filters({"period": "specific_month", "year": 2026, "month": 10,
                           "min_amount": 50, "max_amount": 100})
        q, _, _ = build_transaction_query(f)
        t = accounting_service.totals(q)
        assert t["expense_paise"] == 50_00 + 100_00


def test_min_greater_than_max_raises(app):
    with app.app_context():
        with pytest.raises(ValueError):
            parse_filters({"period": "this_month", "min_amount": 500, "max_amount": 100})


def test_empty_result_set(app):
    with app.app_context():
        f = parse_filters({"period": "specific_month", "year": 2026, "month": 10})
        q, _, _ = build_transaction_query(f)
        t = accounting_service.totals(q)
        assert t["expense_paise"] == 0 and t["total_count"] == 0


def test_custom_period_requires_both_dates():
    with pytest.raises(ValueError, match="Both start and end dates"):
        parse_filters({"period": "custom", "start": "2026-10-01"})


def test_specific_month_rejects_invalid_month():
    with pytest.raises(ValueError, match="Invalid year or month"):
        parse_filters({"period": "specific_month", "year": "2026", "month": "13"})


def test_false_filter_values_are_not_treated_as_true():
    filters = parse_filters({"period": "all", "uncategorized": "0", "confirmed_only": "false"})
    assert filters["uncategorized"] is False
    assert filters["confirmed_only"] is False


def test_invalid_boolean_filter_is_rejected():
    with pytest.raises(ValueError, match="Invalid confirmed_only filter"):
        parse_filters({"confirmed_only": "sometimes"})