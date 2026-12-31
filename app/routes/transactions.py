from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from ..extensions import db
from ..models import Transaction, Category
from ..services.filter_service import parse_filters, build_transaction_query
from ..services.categorization_service import CategorizationService
from ..services.transaction_service import save_transaction_from_form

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
    try:
        page = int(request.args.get("page", 1))
    except (TypeError, ValueError):
        abort(400, description="Page must be a positive integer.")
    if page < 1:
        abort(400, description="Page must be a positive integer.")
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
            tx = save_transaction_from_form(Transaction(), request.form)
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
            save_transaction_from_form(tx, request.form)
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
