from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from ..extensions import db
from ..models import Transaction, Category
from ..utils.money import to_paise
from ..services.filter_service import parse_filters, build_transaction_query
from ..services.categorization_service import CategorizationService

bp = Blueprint("transactions", __name__)


def _form_choices():
    cats = Category.query.order_by(Category.type, Category.name).all()
    return cats


@bp.route("/")
def list_view():
    try:
        filters = parse_filters(request.args)
    except ValueError as e:
        flash(str(e), "error")
        filters = parse_filters({"period": "this_month"})
    q, start, end = build_transaction_query(filters)
    page = int(request.args.get("page", 1))
    per_page = 25
    pagination = q.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False)
    return render_template(
        "transactions.html",
        page=pagination,
        filters=filters,
        categories=_form_choices(),
        start=start, end=end,
    )


@bp.route("/new", methods=["GET", "POST"])
def new():
    if request.method == "POST":
        try:
            tx = _save_from_form(Transaction())
            db.session.add(tx)
            db.session.commit()
            flash("Transaction saved.", "success")
            if request.form.get("save_and_add") == "1":
                return redirect(url_for("transactions.new"))
            return redirect(url_for("transactions.list_view"))
        except ValueError as e:
            db.session.rollback()
            flash(str(e), "error")
    return render_template(
        "transaction_form.html",
        tx=None, categories=_form_choices(), today=date.today().isoformat(),
    )


@bp.route("/<int:tx_id>/edit", methods=["GET", "POST"])
def edit(tx_id):
    tx = db.session.get(Transaction, tx_id)
    if not tx or tx.deleted_at is not None:
        abort(404)
    if request.method == "POST":
        try:
            _save_from_form(tx)
            db.session.commit()
            flash("Transaction updated.", "success")
            return redirect(url_for("transactions.list_view"))
        except ValueError as e:
            db.session.rollback()
            flash(str(e), "error")
    return render_template(
        "transaction_form.html",
        tx=tx, categories=_form_choices(),
        today=date.today().isoformat(),
    )


@bp.route("/<int:tx_id>/delete", methods=["POST"])
def delete(tx_id):
    tx = db.session.get(Transaction, tx_id)
    if not tx or tx.deleted_at is not None:
        abort(404)
    tx.deleted_at = datetime.utcnow()
    db.session.commit()
    flash("Transaction deleted.", "success")
    return redirect(url_for("transactions.list_view"))


def _save_from_form(tx):
    d = request.form.get("date")
    amount = request.form.get("amount")
    ttype = request.form.get("type")
    desc = (request.form.get("description") or "").strip()
    if not d: raise ValueError("Date is required.")
    if not desc: raise ValueError("Description is required.")
    if ttype not in ("debit", "credit", "transfer"): raise ValueError("Invalid type.")
    paise = to_paise(amount)
    if paise is None or paise <= 0:
        raise ValueError("Amount must be a positive number.")
    try:
        dt = datetime.strptime(d, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Invalid date format.")

    tx.transaction_date = dt
    tx.amount_paise = paise
    tx.transaction_type = ttype
    tx.description = desc
    tx.normalized_description = desc.lower().strip()
    tx.category_id = int(request.form["category_id"]) if request.form.get("category_id") else None
    tx.subcategory = (request.form.get("subcategory") or "").strip() or None
    tx.account = (request.form.get("account") or "").strip() or None
    tx.payment_method = (request.form.get("payment_method") or "").strip() or None
    tx.notes = (request.form.get("notes") or "").strip() or None
    tx.is_recurring = request.form.get("is_recurring") == "1"
    tx.is_essential = request.form.get("is_essential") in ("1", "on", "yes")
    tx.category_confirmed = bool(tx.category_id)
    if ttype == "transfer":
        tx.transfer_to_account = (request.form.get("transfer_to_account") or "").strip() or None
    return tx