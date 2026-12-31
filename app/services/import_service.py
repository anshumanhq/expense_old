import csv
import io
from datetime import datetime
from ..extensions import db
from ..models import Transaction, Category
from ..utils.money import to_paise


REQUIRED_COLUMNS = {"date", "description", "amount"}


def preview_rows(text):
    """Return (headers, rows, errors) without writing to DB."""
    reader = csv.DictReader(io.StringIO(text))
    headers = reader.fieldnames or []
    normalized = [h.strip().lower() for h in headers]
    missing = REQUIRED_COLUMNS - set(normalized)
    if missing:
        return headers, [], [f"Missing required columns: {', '.join(sorted(missing))}"]

    mapping = {h.strip().lower(): h for h in headers}
    rows, errors = [], []
    for i, raw in enumerate(reader, start=2):
        def value(column):
            source_column = mapping.get(column)
            return (raw.get(source_column, "") or "").strip() if source_column else ""

        try:
            d = _parse_date(value("date"))
            desc = value("description")
            amt = value("amount")
            if not desc:
                raise ValueError("Empty description")
            if not d:
                raise ValueError(f"Invalid date: {value('date')}")
            paise = abs(to_paise(amt))
            if paise > 2**63 - 1:
                raise ValueError("Amount exceeds the supported paise range.")
            ttype = (value("type") or "debit").lower()
            if ttype not in ("debit", "credit", "transfer"):
                raise ValueError(f"Invalid transaction type: {ttype}")
            rows.append({
                "date": d,
                "description": desc,
                "amount_paise": paise,
                "transaction_type": ttype,
                "category": value("category") or None,
                "subcategory": value("subcategory") or None,
                "account": value("account") or None,
                "payment_method": value("payment_method") or None,
                "notes": value("notes") or None,
                "is_recurring": _parse_bool(value("is_recurring"), default=False),
                "is_essential": _parse_bool(value("is_essential"), default=True),
                "transfer_group_id": value("transfer_group_id") or None,
                "transfer_to_account": value("transfer_to_account") or None,
                "row": i,
            })
        except (TypeError, ValueError) as e:
            errors.append(f"Row {i}: {e}")
    return headers, rows, errors


def commit_import(rows, skip_duplicates=True):
    created, skipped = 0, 0
    try:
        cat_cache = {c.name.lower(): c for c in Category.query.all()}
        for r in rows:
            if skip_duplicates:
                existing = Transaction.query.filter(
                    Transaction.transaction_date == r["date"],
                    Transaction.amount_paise == r["amount_paise"],
                    Transaction.description == r["description"],
                    Transaction.transaction_type == r["transaction_type"],
                    Transaction.deleted_at.is_(None),
                ).first()
                if existing:
                    skipped += 1
                    continue
            cat = cat_cache.get((r.get("category") or "").lower()) if r.get("category") else None
            tx = Transaction(
                transaction_date=r["date"],
                amount_paise=r["amount_paise"],
                transaction_type=r["transaction_type"],
                description=r["description"],
                category_id=cat.id if cat else None,
                subcategory=r.get("subcategory"),
                account=r.get("account"),
                payment_method=r.get("payment_method"),
                notes=r.get("notes"),
                is_recurring=r.get("is_recurring", False),
                is_essential=r.get("is_essential", True),
                transfer_group_id=r.get("transfer_group_id"),
                transfer_to_account=r.get("transfer_to_account"),
                category_confirmed=bool(cat),
            )
            db.session.add(tx)
            created += 1
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return {"created": created, "skipped": skipped}


def _parse_date(v):
    if not v:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(v, fmt).date()
        except (TypeError, ValueError):
            continue
    return None


def _parse_bool(value, default):
    if value in (None, ""):
        return default
    normalized = str(value).strip().lower()
    if normalized in ("1", "true", "yes", "y"):
        return True
    if normalized in ("0", "false", "no", "n"):
        return False
    raise ValueError(f"Invalid boolean value: {value}")