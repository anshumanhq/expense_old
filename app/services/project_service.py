import json
from datetime import date

from ..extensions import db
from ..models import Goal, Project, ProjectChange, ProjectMilestone


PROJECT_STATUSES = {"idea", "planning", "active", "on_hold", "completed", "cancelled", "archived"}
PROJECT_PRIORITIES = {"low", "medium", "high"}


def create_project(form):
    title = (form.get("title") or "").strip()
    if not title:
        raise ValueError("Project title is required.")
    if len(title) > 200:
        raise ValueError("Project title must be 200 characters or fewer.")
    status = form.get("status", "idea")
    priority = form.get("priority", "medium")
    if status not in PROJECT_STATUSES:
        raise ValueError("Invalid project status.")
    if priority not in PROJECT_PRIORITIES:
        raise ValueError("Invalid project priority.")

    goal = None
    raw_goal_id = form.get("goal_id")
    if raw_goal_id:
        try:
            goal_id = int(raw_goal_id)
        except (TypeError, ValueError):
            raise ValueError("Invalid linked goal.") from None
        goal = db.session.get(Goal, goal_id)
        if goal is None:
            raise ValueError("Linked goal does not exist.")

    start_date = _parse_date(form.get("start_date"), "start date")
    target_date = _parse_date(form.get("target_date"), "target date")
    if start_date and target_date and target_date < start_date:
        raise ValueError("Project target date cannot be before its start date.")

    project = Project(
        title=title,
        description=(form.get("description") or "").strip() or None,
        category=(form.get("category") or "other").strip() or "other",
        status=status,
        priority=priority,
        goal=goal,
        start_date=start_date,
        target_date=target_date,
    )
    db.session.add(project)
    db.session.flush()
    db.session.add(
        ProjectChange(
            project_id=project.id,
            change_type="created",
            old_values="{}",
            new_values=json.dumps({"status": project.status, "progress": project.progress}),
        )
    )
    return project


def add_milestone(project, form):
    title = (form.get("title") or "").strip()
    if not title:
        raise ValueError("Milestone title is required.")
    if len(title) > 200:
        raise ValueError("Milestone title must be 200 characters or fewer.")
    milestone = ProjectMilestone(
        project=project,
        title=title,
        due_date=_parse_date(form.get("due_date"), "milestone due date"),
    )
    db.session.add(milestone)
    return milestone


def set_milestone_completed(milestone, completed):
    from ..utils.clock import utcnow_naive
    old_progress = milestone.project.progress
    milestone.is_completed = completed
    milestone.completed_at = utcnow_naive() if completed else None
    project = milestone.project
    total = len(project.milestones)
    if total:
        project.progress = round(
            sum(item.is_completed for item in project.milestones) / total * 100
        )
    if project.progress != old_progress:
        db.session.add(
            ProjectChange(
                project=project,
                change_type="milestone_progress",
                old_values=json.dumps({"progress": old_progress}),
                new_values=json.dumps({"progress": project.progress}),
            )
        )
    return milestone


def update_project_status(project, status):
    if status not in PROJECT_STATUSES:
        raise ValueError("Invalid project status.")
    if project.status == status:
        return project
    old_status = project.status
    project.status = status
    db.session.add(
        ProjectChange(
            project=project,
            change_type="status",
            old_values=json.dumps({"status": old_status}),
            new_values=json.dumps({"status": status}),
        )
    )
    return project


def _parse_date(value, label):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None
