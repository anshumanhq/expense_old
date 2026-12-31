from datetime import date

from app.extensions import db
from app.models import Category, Transaction


def _transaction_form(**overrides):
    form = {
        "date": "2026-10-05",
        "amount": "10.25",
        "type": "debit",
        "description": "Coffee",
    }
    form.update(overrides)
    return form


def test_transfer_form_saves_destination(client, app):
    response = client.post(
        "/transactions/new",
        data=_transaction_form(type="transfer", transfer_to_account="Savings"),
    )
    assert response.status_code == 302

    with app.app_context():
        transfer = Transaction.query.one()
        assert transfer.transaction_type == "transfer"
        assert transfer.transfer_to_account == "Savings"
        assert transfer.amount_paise == 1025


def test_transfer_destination_input_is_in_form(client):
    response = client.get("/transactions/new")
    assert response.status_code == 200
    assert b'name="transfer_to_account"' in response.data


def test_edit_and_soft_delete_preserve_transaction_history(client, app):
    with app.app_context():
        transaction = Transaction(
            transaction_date=date(2026, 10, 5),
            amount_paise=1000,
            transaction_type="debit",
            description="Original",
        )
        db.session.add(transaction)
        db.session.commit()
        transaction_id = transaction.id

    response = client.post(
        f"/transactions/{transaction_id}/edit",
        data=_transaction_form(amount="15.50", description="Updated"),
    )
    assert response.status_code == 302

    with app.app_context():
        transaction = db.session.get(Transaction, transaction_id)
        assert transaction.amount_paise == 1550
        assert transaction.description == "Updated"

    response = client.post(f"/transactions/{transaction_id}/delete")
    assert response.status_code == 302
    with app.app_context():
        transaction = db.session.get(Transaction, transaction_id)
        assert transaction.deleted_at is not None


def test_invalid_category_is_rejected_without_creating_transaction(client, app):
    response = client.post(
        "/transactions/new",
        data=_transaction_form(category_id="999999"),
    )
    assert response.status_code == 200
    assert b"Selected category does not exist." in response.data

    with app.app_context():
        assert Transaction.query.count() == 0


def test_category_type_must_match_transaction_type(client, app):
    with app.app_context():
        income_category = Category.query.filter_by(type="income").first()
        category_id = income_category.id
    response = client.post(
        "/transactions/new",
        data=_transaction_form(type="debit", category_id=str(category_id)),
    )
    assert response.status_code == 200
    assert b"does not match the transaction type" in response.data

    with app.app_context():
        assert Transaction.query.count() == 0


def test_invalid_page_returns_bad_request(client):
    assert client.get("/transactions/?page=not-a-number").status_code == 400
    assert client.get("/transactions/?page=0").status_code == 400


def test_category_with_transaction_history_cannot_be_deleted(client, app):
    with app.app_context():
        category = Category(name="Keep History", type="expense", is_default=False)
        db.session.add(category)
        db.session.commit()
        transaction = Transaction(
            transaction_date=date(2026, 10, 5),
            amount_paise=1200,
            transaction_type="debit",
            description="Historical transaction",
            category_id=category.id,
        )
        db.session.add(transaction)
        db.session.commit()
        category_id = category.id
        transaction_id = transaction.id

    response = client.post(f"/categories/{category_id}/delete")
    assert response.status_code == 302

    with app.app_context():
        assert db.session.get(Category, category_id) is not None
        assert db.session.get(Transaction, transaction_id).category_id == category_id
