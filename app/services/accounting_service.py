from datetime import date
from sqlalchemy import func, and_
from ..extensions import db
from ..models import Transaction


def totals(query=None):
    """Compute total expense, income, transfer for a filtered query (or all)."""
    q = query if query is not None else Transaction.query.filter(Transaction.deleted_at.is_(None))
    base = q.with_entities(
        Transaction.transaction_type,
        func.coalesce(func.sum(Transaction.amount_paise), 0),
        func.count(Transaction.id),
    ).group_by(Transaction.transaction_type).all()

    out = {
        "expense_paise": 0,
        "income_paise": 0,
        "transfer_paise": 0,
        "expense_count": 0,
        "income_count": 0,
        "transfer_count": 0,
    }
    for ttype, total, cnt in base:
        if ttype == "debit":
            out["expense_paise"] = int(total or 0)
            out["expense_count"] = cnt
        elif ttype == "credit":
            out["income_paise"] = int(total or 0)
            out["income_count"] = cnt
        elif ttype == "transfer":
            out["transfer_paise"] = int(total or 0)
            out["transfer_count"] = cnt

    out["net_paise"] = out["income_paise"] - out["expense_paise"]
    out["total_count"] = out["expense_count"] + out["income_count"] + out["transfer_count"]
    out["avg_expense_paise"] = (
        out["expense_paise"] // out["expense_count"] if out["expense_count"] else 0
    )
    return out


def largest_expense(query):
    row = (
        query.filter(Transaction.transaction_type == "debit")
        .order_by(Transaction.amount_paise.desc())
        .first()
    )
    return row


def category_breakdown(query):
    rows = (
        query.filter(Transaction.transaction_type == "debit")
        .outerjoin(Transaction.category)
        .with_entities(
            Transaction.category_id,
            func.coalesce(func.sum(Transaction.amount_paise), 0),
            func.count(Transaction.id),
        )
        .group_by(Transaction.category_id)
        .all()
    )
    result = []
    from ..models import Category
    total = sum(int(r[1]) for r in rows) or 1
    for cat_id, total_paise, cnt in rows:
        cat = db.session.get(Category, cat_id) if cat_id else None
        result.append({
            "category_id": cat_id,
            "name": cat.name if cat else "Uncategorized",
            "color": cat.color if cat else "#94a3b8",
            "total_paise": int(total_paise),
            "count": cnt,
            "avg_paise": int(total_paise) // cnt if cnt else 0,
            "pct": round(int(total_paise) / total * 100, 1),
        })
    result.sort(key=lambda r: r["total_paise"], reverse=True)
    return result


def daily_series(query):
    rows = (
        query.filter(Transaction.transaction_type.in_(("debit", "credit")))
        .with_entities(
            Transaction.transaction_date,
            Transaction.transaction_type,
            func.coalesce(func.sum(Transaction.amount_paise), 0),
        )
        .group_by(Transaction.transaction_date, Transaction.transaction_type)
        .order_by(Transaction.transaction_date)
        .all()
    )
    data = {}
    for d, t, s in rows:
        key = d.isoformat()
        if key not in data:
            data[key] = {"date": key, "expense": 0, "income": 0}
        if t == "debit":
            data[key]["expense"] = int(s) / 100
        else:
            data[key]["income"] = int(s) / 100
    return list(data.values())


def payment_method_breakdown(query):
    rows = (
        query.filter(Transaction.transaction_type == "debit")
        .with_entities(
            func.coalesce(Transaction.payment_method, "Unspecified"),
            func.sum(Transaction.amount_paise),
        )
        .group_by(Transaction.payment_method)
        .all()
    )
    return [{"name": r[0] or "Unspecified", "total": int(r[1]) / 100} for r in rows]