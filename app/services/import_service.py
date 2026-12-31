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
        try:
            d = _parse_date(raw.get(mapping["date"], "").strip())
            desc = raw.get(mapping["description"], "").strip()
            amt = raw.get(mapping["amount"], "").strip()
            if not desc:
                raise ValueError("Empty description")
            if not d:
                raise ValueError(f"Invalid date: {raw.get(mapping['date'])}")
            paise = abs(to_paise(amt))
            ttype = (raw.get(mapping.get("type", ""), "") or "debit").lower()
            if ttype not in ("debit", "credit", "transfer"):
                ttype = "debit"
            rows.append({
                "date": d,
                "description": desc,
                "amount_paise": paise,
                "transaction_type": ttype,
                "category": raw.get(mapping.get("category", ""), "").strip() or None,
                "payment_method": raw.get(mapping.get("payment_method", ""), "").strip() or None,
                "notes": raw.get(mapping.get("notes", ""), "").strip() or None,
                "row": i,
            })
        except Exception as e:
            errors.append(f"Row {i}: {e}")
    return headers, rows, errors


def commit_import(rows, skip_duplicates=True):
    created, skipped = 0, 0
    cat_cache = {c.name.lower(): c for c in Category.query.all()}
    for r in rows:
        if skip_duplicates:
            existing = Transaction.query.filter(
                Transaction.transaction_date == r["date"],
                Transaction.amount_paise == r["amount_paise"],
                Transaction.description == r["description"],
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
            payment_method=r.get("payment_method"),
            notes=r.get("notes"),
            category_confirmed=bool(cat),
        )
        db.session.add(tx)
        created += 1
    db.session.commit()
    return {"created": created, "skipped": skipped}


def _parse_date(v):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(v, fmt).date()
        except Exception:
            continue
    return None