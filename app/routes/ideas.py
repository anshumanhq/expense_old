from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Goal, Idea
from ..services import idea_service


bp = Blueprint("ideas", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            idea_service.create_idea(request.form)
            db.session.commit()
            flash("Idea captured in the inbox; it is not an active commitment.", "success")
            return redirect(url_for("ideas.index"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    ideas = Idea.query.order_by(Idea.captured_at.desc(), Idea.id.desc()).all()
    return render_template(
        "ideas.html",
        ideas=ideas,
        goals=Goal.query.filter_by(status="active").order_by(Goal.title).all(),
        statuses=sorted(idea_service.IDEA_STATUSES),
        priorities=sorted(idea_service.IDEA_PRIORITIES),
    )


@bp.post("/<int:idea_id>/status")
def update_status(idea_id):
    idea = db.session.get(Idea, idea_id)
    if idea is None:
        return render_template("error.html", code=404, message="Idea not found."), 404
    try:
        idea_service.update_status(idea, request.form.get("status"))
        db.session.commit()
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        flash("Idea status updated.", "success")
    return redirect(url_for("ideas.index"))


@bp.post("/<int:idea_id>/convert")
def convert(idea_id):
    idea = db.session.get(Idea, idea_id)
    if idea is None:
        return render_template("error.html", code=404, message="Idea not found."), 404
    try:
        idea_service.convert_idea(idea, request.form.get("target_type"))
        db.session.commit()
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        flash("Idea converted; source idea was retained.", "success")
    return redirect(url_for("ideas.index"))
