import json
from datetime import date

from ..extensions import db
from ..models import Goal, Project, Task, TaskChange, TaskDependency


TASK_STATUSES = {"inbox", "planned", "in_progress", "waiting", "blocked", "completed", "cancelled"}
TASK_PRIORITIES = {"low", "medium", "high"}


def create_task(form):
    title = (form.get("title") or "").strip()
    if not title:
        raise ValueError("Task title is required.")
    if len(title) > 200:
        raise ValueError("Task title must be 200 characters or fewer.")
    status = form.get("status", "inbox")
    priority = form.get("priority", "medium")
    if status not in TASK_STATUSES:
        raise ValueError("Invalid task status.")
    if priority not in TASK_PRIORITIES:
        raise ValueError("Invalid task priority.")

    estimated_minutes = _optional_positive_int(
        form.get("estimated_minutes"), "estimated duration"
    )
    start_date = _parse_date(form.get("start_date"), "start date")
    due_date = _parse_date(form.get("due_date"), "due date")
    if start_date and due_date and due_date < start_date:
        raise ValueError("Task due date cannot be before its start date.")

    task = Task(
        title=title,
        description=(form.get("description") or "").strip() or None,
        category=(form.get("category") or "personal").strip() or "personal",
        status=status,
        priority=priority,
        start_date=start_date,
        due_date=due_date,
        estimated_minutes=estimated_minutes,
        goal=_linked_record(Goal, form.get("goal_id"), "goal"),
        project=_linked_record(Project, form.get("project_id"), "project"),
    )
    if task.status == "completed":
        from ..utils.clock import utcnow_naive
        task.completed_at = utcnow_naive()
    db.session.add(task)
    db.session.flush()
    db.session.add(
        TaskChange(
            task_id=task.id,
            change_type="created",
            old_values="{}",
            new_values=_snapshot_json(task),
        )
    )
    return task


def update_task_status(task, status):
    if status not in TASK_STATUSES:
        raise ValueError("Invalid task status.")
    if task.status == status:
        return task
    if status == "completed":
        blocker = (
            db.session.query(Task.id)
            .join(TaskDependency, TaskDependency.depends_on_id == Task.id)
            .filter(
                TaskDependency.task_id == task.id,
                Task.status != "completed",
            )
            .first()
        )
        if blocker:
            raise ValueError("Complete all dependency tasks before completing this task.")
    old_values = _snapshot(task)
    task.status = status
    if status == "completed":
        from ..utils.clock import utcnow_naive
        task.completed_at = utcnow_naive()
    elif task.completed_at:
        task.completed_at = None
    db.session.add(
        TaskChange(
            task=task,
            change_type="status",
            old_values=json.dumps(old_values, sort_keys=True),
            new_values=_snapshot_json(task),
        )
    )
    return task


def add_dependency(task, dependency):
    if task.id == dependency.id:
        raise ValueError("A task cannot depend on itself.")
    graph = {}
    for task_id, depends_on_id in db.session.query(
        TaskDependency.task_id, TaskDependency.depends_on_id
    ).all():
        graph.setdefault(task_id, set()).add(depends_on_id)
    pending = [dependency.id]
    visited = set()
    while pending:
        current = pending.pop()
        if current == task.id:
            raise ValueError("Task dependency would create a cycle.")
        if current not in visited:
            visited.add(current)
            pending.extend(graph.get(current, ()))

    existing = db.session.get(TaskDependency, (task.id, dependency.id))
    if existing:
        return existing
    link = TaskDependency(task_id=task.id, depends_on_id=dependency.id)
    db.session.add(link)
    return link


def _linked_record(model, value, label):
    if not value:
        return None
    try:
        identifier = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None
    record = db.session.get(model, identifier)
    if record is None:
        raise ValueError(f"Selected {label} does not exist.")
    return record


def _parse_date(value, label):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None


def _optional_positive_int(value, label):
    if not value:
        return None
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label.capitalize()} must be a positive whole number.") from None
    if number <= 0:
        raise ValueError(f"{label.capitalize()} must be a positive whole number.")
    return number


def _snapshot(task):
    return {
        "title": task.title,
        "description": task.description,
        "category": task.category,
        "status": task.status,
        "priority": task.priority,
        "start_date": task.start_date.isoformat() if task.start_date else None,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "estimated_minutes": task.estimated_minutes,
        "goal_id": task.goal_id,
        "project_id": task.project_id,
    }


def _snapshot_json(task):
    return json.dumps(_snapshot(task), sort_keys=True)
