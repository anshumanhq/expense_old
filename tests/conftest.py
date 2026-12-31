import pytest
from datetime import date
from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models import Transaction, Category
from app.services.categorization_service import seed_default_categories


@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        seed_default_categories()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def make_tx(app, dt, amount_rupees, ttype="debit", desc="x", category=None):
    from app.utils.money import to_paise
    with app.app_context():
        cat_id = None
        if category:
            cat_id = Category.query.filter_by(name=category).first().id
        tx = Transaction(
            transaction_date=dt,
            amount_paise=to_paise(amount_rupees),
            transaction_type=ttype,
            description=desc,
            category_id=cat_id,
            category_confirmed=bool(cat_id),
        )
        db.session.add(tx)
        db.session.commit()
        return tx.id