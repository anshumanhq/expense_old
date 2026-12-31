from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import func
from ..extensions import db
from ..models import Budget, Category, Transaction
from ..utils.money import to_paise
from ..utils.date_utils import month_range

bp = Blueprint("budgets", __name__)


def _current_ym():
    t = date.today()
    return t.year, t.month


@bp.route("/", methods=["GET", "POST"])
def index():
    year, month = _current_ym()
    if request.args.get("year"):
        year = int(request.args["year"])
    if request.args.get("month"):
        month = int(request.args["month"])

    if request.method == "POST":
        try:
            cat_id = request.form.get("category_id")
            amount = request.form.get("amount")
            paise = to_paise(amount)
            if paise is None or paise < 0:
                raise ValueError("Invalid budget amount")
            cat_id = int(cat_id) if cat_id else None
            existing = Budget.query.filter_by(
                category_id=cat_id, year=year, month=month).first()
            if existing:
                existing.amount_paise = paise
            else:
                db.session.add(Budget(category_id=cat_id, year=year, month=month,
                                     amount_paise=paise))
            db.session.commit()
            flash("Budget saved.", "success")
        except ValueError as e:
            db.session.rollback()
            flash(str(e), "error")
        return redirect(url_for("budgets.index", year=year, month=month))

    start, end = month_range(year, month)
    rows = []
    budgets = Budget.query.filter_by(year=year, month=month).all()
    spending = dict(
        Transaction.query
        .filter(Transaction.transaction_type == "debit",
                Transaction.deleted_at.is_(None),
                Transaction.transaction_date >= start,
                Transaction.transaction_date < end)
        .with_entities(Transaction.category_id, func.sum(Transaction.amount_paise))
        .group_by(Transaction.category_id).all()
    )
    overall_budget = next((b for b in budgets if b.category_id is None), None)
    total_spent = sum(int(v or 0) for v in spending.values())
    for b in budgets:
        if b.category_id is None:
            spent = total_spent
            name = "Overall Budget"
        else:
            spent = int(spending.get(b.category_id, 0) or 0)
            cat = db.session.get(Category, b.category_id)
            name = cat.name if cat else "Unknown"
        pct = round(spent / b.amount_paise * 100, 1) if b.amount_paise else 0
        rows.append({
            "id": b.id,
            "name": name,
            "budget_paise": b.amount_paise,
            "spent_paise": spent,
            "remaining_paise": b.amount_paise - spent,
            "pct": pct,
        })

    return render_template(
        "budgets.html",
        year=year, month=month, rows=rows,
        overall_budget=overall_budget,
        total_spent_paise=total_spent,
        categories=Category.query.filter_by(type="expense").order_by(Category.name).all(),
    )