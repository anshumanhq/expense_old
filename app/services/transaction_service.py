from datetime import datetime

from ..extensions import db
from ..models import Category
from ..utils.money import to_paise


def save_transaction_from_form(transaction, form):
    """Validate and apply transaction form values without committing them."""
    raw_date = form.get("date")
    description = (form.get("description") or "").strip()
    transaction_type = form.get("type")

    if not raw_date:
        raise ValueError("Date is required.")
    if not description:
        raise ValueError("Description is required.")
    if len(description) > 500:
        raise ValueError("Description must be 500 characters or fewer.")
    if transaction_type not in ("debit", "credit", "transfer"):
        raise ValueError("Invalid type.")

    try:
        transaction_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("Invalid date format.") from None

    amount_paise = to_paise(form.get("amount"))
    if amount_paise is None or amount_paise <= 0:
        raise ValueError("Amount must be a positive number.")

    category_id = None
    raw_category_id = form.get("category_id")
    if raw_category_id:
        try:
            category_id = int(raw_category_id)
        except (TypeError, ValueError):
            raise ValueError("Invalid category.") from None
        category = db.session.get(Category, category_id)
        if category is None:
            raise ValueError("Selected category does not exist.")
        expected_category_type = {
            "debit": "expense",
            "credit": "income",
            "transfer": "transfer",
        }[transaction_type]
        if category.type != expected_category_type:
            raise ValueError("Selected category does not match the transaction type.")

    subcategory = (form.get("subcategory") or "").strip() or None
    account = (form.get("account") or "").strip() or None
    payment_method = (form.get("payment_method") or "").strip() or None
    transfer_to_account = (form.get("transfer_to_account") or "").strip() or None
    if subcategory and len(subcategory) > 80:
        raise ValueError("Subcategory must be 80 characters or fewer.")
    if account and len(account) > 80:
        raise ValueError("Account must be 80 characters or fewer.")
    if payment_method and len(payment_method) > 40:
        raise ValueError("Payment method must be 40 characters or fewer.")
    if transaction_type == "transfer" and transfer_to_account and len(transfer_to_account) > 80:
        raise ValueError("Transfer destination must be 80 characters or fewer.")

    transaction.transaction_date = transaction_date
    transaction.amount_paise = amount_paise
    transaction.transaction_type = transaction_type
    transaction.description = description
    transaction.normalized_description = description.lower()
    transaction.category_id = category_id
    transaction.subcategory = subcategory
    transaction.account = account
    transaction.payment_method = payment_method
    transaction.notes = (form.get("notes") or "").strip() or None
    transaction.is_recurring = form.get("is_recurring") == "1"
    transaction.is_essential = form.get("is_essential") in ("1", "on", "yes")
    transaction.category_confirmed = bool(category_id)
    transaction.transfer_to_account = transfer_to_account if transaction_type == "transfer" else None
    return transaction
