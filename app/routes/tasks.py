from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Goal, Project, Task, TaskDependency
from ..services import task_service


bp = Blueprint("tasks", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            task_service.create_task(request.form)
            db.session.commit()
            flash("Task created.", "success")
            return redirect(url_for("tasks.index"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    status = request.args.get("status")
    query = Task.query
    if status:
        if status not in task_service.TASK_STATUSES:
            flash("Invalid task status filter.", "error")
            status = None
        else:
            query = query.filter_by(status=status)
    tasks = query.order_by(Task.due_date.is_(None), Task.due_date, Task.id.desc()).all()
    dependency_rows = (
        db.session.query(TaskDependency.task_id, Task.title)
        .join(Task, Task.id == TaskDependency.depends_on_id)
        .all()
    )
    task_labels = {task.id: task.title for task in tasks}
    dependency_map = {}
    for task_id, title in dependency_rows:
        dependency_map.setdefault(task_id, []).append(title)
    return render_template(
        "tasks.html",
        tasks=tasks,
        task_labels=task_labels,
        dependency_map=dependency_map,
        selected_status=status or "",
        statuses=sorted(task_service.TASK_STATUSES),
        priorities=sorted(task_service.TASK_PRIORITIES),
        goals=Goal.query.filter_by(status="active").order_by(Goal.title).all(),
        projects=Project.query.filter(Project.status.in_(("idea", "planning", "active", "on_hold")))
        .order_by(Project.title)
        .all(),
    )


@bp.post("/<int:task_id>/status")
def update_status(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return render_template("error.html", code=404, message="Task not found."), 404
    try:
        task_service.update_task_status(task, request.form.get("status"))
        db.session.commit()
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        flash("Task status updated.", "success")
    return redirect(url_for("tasks.index"))


@bp.post("/<int:task_id>/dependencies")
def add_dependency(task_id):
    task = db.session.get(Task, task_id)
    dependency = db.session.get(Task, request.form.get("depends_on_id", type=int))
    if task is None or dependency is None:
        return render_template("error.html", code=404, message="Task not found."), 404
    try:
        task_service.add_dependency(task, dependency)
        db.session.commit()
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        flash("Task dependency saved.", "success")
    return redirect(url_for("tasks.index"))
