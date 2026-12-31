from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import JournalEntry
from ..services import journal_service


bp = Blueprint("journal", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            journal_service.create_entry(request.form)
            db.session.commit()
            flash("Journal entry saved.", "success")
            return redirect(url_for("journal.index"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    selected_date = request.args.get("date", "")
    query = JournalEntry.query
    if selected_date:
        try:
            selected = date.fromisoformat(selected_date)
        except ValueError:
            flash("Invalid journal date filter.", "error")
        else:
            query = query.filter_by(entry_date=selected)
    entries = query.order_by(JournalEntry.entry_date.desc(), JournalEntry.id.desc()).limit(100).all()
    return render_template(
        "journal.html",
        entries=entries,
        today=date.today().isoformat(),
        selected_date=selected_date,
    )
