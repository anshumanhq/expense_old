from datetime import date
from app.services import accounting_service
from app.services.filter_service import parse_filters, build_transaction_query
from tests.conftest import make_tx


def test_expense_and_income_totals(app):
    make_tx(app, date(2026, 10, 5), 500, "debit", "food")
    make_tx(app, date(2026, 10, 6), 700, "debit", "bus")
    make_tx(app, date(2026, 10, 7), 10000, "credit", "salary")
    make_tx(app, date(2026, 10, 8), 2000, "transfer", "to bank")

    with app.app_context():
        t = accounting_service.totals()
        assert t["expense_paise"] == 120000
        assert t["income_paise"] == 1000000
        assert t["transfer_paise"] == 200000
        assert t["net_paise"] == 1000000 - 120000


def test_net_excludes_transfers(app):
    make_tx(app, date(2026, 10, 5), 100, "debit")
    make_tx(app, date(2026, 10, 6), 50, "credit")
    make_tx(app, date(2026, 10, 7), 9999, "transfer")
    with app.app_context():
        t = accounting_service.totals()
        assert t["net_paise"] == 5000 - 10000


def test_deleted_excluded(app):
    tid = make_tx(app, date(2026, 10, 5), 500, "debit")
    with app.app_context():
        from app.extensions import db
        from app.models import Transaction
        tx = db.session.get(Transaction, tid)
        from datetime import datetime
        tx.deleted_at = datetime.utcnow()
        db.session.commit()
        t = accounting_service.totals()
        assert t["expense_paise"] == 0