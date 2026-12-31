from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Goal, Project, ProjectMilestone
from ..services import project_service


bp = Blueprint("projects", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            project_service.create_project(request.form)
            db.session.commit()
            flash("Project created.", "success")
            return redirect(url_for("projects.index"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    projects = Project.query.order_by(Project.status, Project.target_date, Project.id).all()
    return render_template(
        "projects.html",
        projects=projects,
        goals=Goal.query.filter_by(status="active").order_by(Goal.title).all(),
        statuses=sorted(project_service.PROJECT_STATUSES),
        priorities=sorted(project_service.PROJECT_PRIORITIES),
    )


@bp.route("/<int:project_id>", methods=["GET", "POST"])
def detail(project_id):
    project = db.session.get(Project, project_id)
    if project is None:
        return render_template("error.html", code=404, message="Project not found."), 404
    if request.method == "POST":
        try:
            project_service.add_milestone(project, request.form)
            db.session.commit()
            flash("Milestone added.", "success")
            return redirect(url_for("projects.detail", project_id=project.id))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
            project = db.session.get(Project, project_id)
    return render_template("project_detail.html", project=project)


@bp.post("/milestones/<int:milestone_id>/toggle")
def toggle_milestone(milestone_id):
    milestone = db.session.get(ProjectMilestone, milestone_id)
    if milestone is None:
        return render_template("error.html", code=404, message="Milestone not found."), 404
    completed = request.form.get("completed") == "1"
    project_service.set_milestone_completed(milestone, completed)
    db.session.commit()
    flash("Milestone progress updated.", "success")
    return redirect(url_for("projects.detail", project_id=milestone.project_id))


@bp.post("/<int:project_id>/status")
def update_status(project_id):
    project = db.session.get(Project, project_id)
    if project is None:
        return render_template("error.html", code=404, message="Project not found."), 404
    try:
        project_service.update_project_status(project, request.form.get("status"))
        db.session.commit()
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        flash("Project status updated.", "success")
    return redirect(url_for("projects.detail", project_id=project.id))
