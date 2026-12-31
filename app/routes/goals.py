from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Goal
from ..services import goal_service


bp = Blueprint("goals", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            goal_service.create_goal(request.form)
            db.session.commit()
            flash("Goal created.", "success")
            return redirect(url_for("goals.index"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")

    goals = Goal.query.order_by(Goal.status, Goal.target_date, Goal.id).all()
    return render_template(
        "goals.html",
        goals=goals,
        parent_goals=goals,
        timeframes=sorted(goal_service.GOAL_TIMEFRAMES),
        categories=sorted(goal_service.GOAL_CATEGORIES),
        statuses=sorted(goal_service.GOAL_STATUSES),
        priorities=sorted(goal_service.GOAL_PRIORITIES),
    )


@bp.route("/<int:goal_id>/edit", methods=["GET", "POST"])
def edit(goal_id):
    goal = db.session.get(Goal, goal_id)
    if goal is None:
        return render_template("error.html", code=404, message="Goal not found."), 404
    if request.method == "POST":
        try:
            goal_service.update_goal(goal, request.form)
            db.session.commit()
            flash("Goal updated and change history recorded.", "success")
            return redirect(url_for("goals.index"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
            goal = db.session.get(Goal, goal_id)
    parent_goals = Goal.query.filter(Goal.id != goal_id).order_by(Goal.title).all()
    return render_template(
        "goal_form.html",
        goal=goal,
        parent_goals=parent_goals,
        timeframes=sorted(goal_service.GOAL_TIMEFRAMES),
        categories=sorted(goal_service.GOAL_CATEGORIES),
        statuses=sorted(goal_service.GOAL_STATUSES),
        priorities=sorted(goal_service.GOAL_PRIORITIES),
    )
