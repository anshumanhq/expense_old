from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from ..extensions import db
from ..models import Budget, Category, Transaction

bp = Blueprint("categories", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            name = request.form["name"].strip()
            if not name:
                raise ValueError("Name required")
            if Category.query.filter_by(name=name).first():
                raise ValueError("Category already exists")
            cat = Category(
                name=name,
                type=request.form.get("type", "expense"),
                color=request.form.get("color", "#6366f1"),
                icon=request.form.get("icon", "tag"),
                subcategories=request.form.get("subcategories", ""),
                is_default=False,
            )
            db.session.add(cat)
            db.session.commit()
            flash("Category created.", "success")
        except ValueError as e:
            db.session.rollback()
            flash(str(e), "error")
        return redirect(url_for("categories.index"))
    cats = Category.query.order_by(Category.type, Category.name).all()
    return render_template("categories.html", categories=cats)


@bp.route("/<int:cat_id>/delete", methods=["POST"])
def delete(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        flash("Not found.", "error")
    elif cat.is_default:
        flash("Default categories cannot be deleted.", "error")
    elif (
        Transaction.query.filter(
            or_(
                Transaction.category_id == cat.id,
                Transaction.ai_suggested_category_id == cat.id,
            )
        ).first()
        or Budget.query.filter_by(category_id=cat.id).first()
    ):
        flash("Category is in use and cannot be deleted without losing historical data.", "error")
    else:
        db.session.delete(cat)
        db.session.commit()
        flash("Category deleted.", "success")
    return redirect(url_for("categories.index"))