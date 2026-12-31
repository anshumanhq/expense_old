from sqlalchemy import or_
from ..models import Transaction
from ..utils.date_utils import resolve_period
from ..utils.validators import validate_filters


ALLOWED_PERIODS = {
    "today", "yesterday", "this_week", "last_week", "this_month", "last_month",
    "last_3_months", "last_6_months", "this_year", "last_year",
    "specific_month", "custom", "all",
}


def parse_filters(args):
    """Parse request args or dict into a normalized filter dict."""
    def get(k, default=None):
        value = args.get(k)
        return value if value not in (None, "", "all") else default

    def get_bool(k):
        value = get(k)
        if value is None or value is False or value == 0:
            return False
        normalized = str(value).strip().lower()
        if normalized in ("1", "true", "yes", "on"):
            return True
        if normalized in ("0", "false", "no", "off"):
            return False
        raise ValueError(f"Invalid {k} filter.")

    def get_optional_bool(k):
        value = get(k)
        if value is None:
            return None
        normalized = str(value).strip().lower()
        if normalized in ("1", "true", "yes", "on"):
            return "yes"
        if normalized in ("0", "false", "no", "off"):
            return "no"
        raise ValueError(f"Invalid {k} filter.")

    from ..utils.money import to_paise
    filters = {
        "period": get("period", "this_month"),
        "year": get("year"),
        "month": get("month"),
        "start": get("start"),
        "end": get("end"),
        "type": get("type", "all"),
        "category_id": get("category_id"),
        "subcategory": get("subcategory"),
        "uncategorized": get_bool("uncategorized"),
        "min_amount_paise": to_paise(get("min_amount")) if get("min_amount") else None,
        "max_amount_paise": to_paise(get("max_amount")) if get("max_amount") else None,
        "account": get("account"),
        "payment_method": get("payment_method"),
        "keyword": get("keyword"),
        "essential": get_optional_bool("essential"),
        "recurring": get_optional_bool("recurring"),
        "confirmed_only": get_bool("confirmed_only"),
        "min_amount": get("min_amount"),
        "max_amount": get("max_amount"),
    }
    validate_filters(filters)
    try:
        filters["category_id"] = int(filters["category_id"]) if filters["category_id"] else None
    except (TypeError, ValueError):
        raise ValueError("Invalid category id")
    if filters["period"] not in ALLOWED_PERIODS:
        raise ValueError("Invalid date period.")
    resolve_period(
        filters["period"],
        year=filters["year"],
        month=filters["month"],
        start=filters["start"],
        end=filters["end"],
    )
    return filters


def build_transaction_query(filters):
    """Return (query, date_start, date_end)."""
    q = Transaction.query.filter(Transaction.deleted_at.is_(None))
    start, end = resolve_period(
        filters.get("period"),
        year=filters.get("year"),
        month=filters.get("month"),
        start=filters.get("start"),
        end=filters.get("end"),
    )
    if start:
        q = q.filter(Transaction.transaction_date >= start)
    if end:
        q = q.filter(Transaction.transaction_date < end)

    t = filters.get("type")
    if t in ("debit", "credit", "transfer"):
        q = q.filter(Transaction.transaction_type == t)

    if filters.get("category_id"):
        q = q.filter(Transaction.category_id == filters["category_id"])
    elif filters.get("uncategorized"):
        q = q.filter(Transaction.category_id.is_(None))

    if filters.get("subcategory"):
        q = q.filter(Transaction.subcategory == filters["subcategory"])

    if filters.get("min_amount_paise") is not None:
        q = q.filter(Transaction.amount_paise >= filters["min_amount_paise"])
    if filters.get("max_amount_paise") is not None:
        q = q.filter(Transaction.amount_paise <= filters["max_amount_paise"])

    if filters.get("account"):
        q = q.filter(Transaction.account == filters["account"])
    if filters.get("payment_method"):
        q = q.filter(Transaction.payment_method == filters["payment_method"])

    if filters.get("keyword"):
        kw = f"%{filters['keyword']}%"
        q = q.filter(or_(
            Transaction.description.ilike(kw),
            Transaction.notes.ilike(kw),
            Transaction.normalized_description.ilike(kw),
        ))

    if filters.get("essential") in ("yes", "true", "1"):
        q = q.filter(Transaction.is_essential.is_(True))
    elif filters.get("essential") in ("no", "false", "0"):
        q = q.filter(Transaction.is_essential.is_(False))

    if filters.get("recurring") in ("yes", "true", "1"):
        q = q.filter(Transaction.is_recurring.is_(True))
    elif filters.get("recurring") in ("no", "false", "0"):
        q = q.filter(Transaction.is_recurring.is_(False))

    if filters.get("confirmed_only"):
        q = q.filter(Transaction.category_confirmed.is_(True))

    return q, start, end