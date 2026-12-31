from ..extensions import db
from ..models import Goal, Idea


IDEA_STATUSES = {"new", "reviewing", "accepted", "deferred", "rejected"}
IDEA_PRIORITIES = {"low", "medium", "high"}


def create_idea(form):
    title = (form.get("title") or "").strip()
    if not title:
        raise ValueError("Idea title is required.")
    if len(title) > 200:
        raise ValueError("Idea title must be 200 characters or fewer.")

    status = form.get("status", "new")
    priority = form.get("priority", "medium")
    if status not in IDEA_STATUSES:
        raise ValueError("Invalid idea status.")
    if priority not in IDEA_PRIORITIES:
        raise ValueError("Invalid idea priority.")

    goal = None
    raw_goal_id = form.get("goal_id")
    if raw_goal_id:
        try:
            goal_id = int(raw_goal_id)
        except (TypeError, ValueError):
            raise ValueError("Invalid related goal.") from None
        goal = db.session.get(Goal, goal_id)
        if goal is None:
            raise ValueError("Related goal does not exist.")

    raw_effort = form.get("estimated_effort_minutes")
    effort = None
    if raw_effort:
        try:
            effort = int(raw_effort)
        except (TypeError, ValueError):
            raise ValueError("Estimated effort must be a positive whole number.") from None
        if effort <= 0:
            raise ValueError("Estimated effort must be a positive whole number.")

    idea = Idea(
        title=title,
        description=(form.get("description") or "").strip() or None,
        category=(form.get("category") or "other").strip() or "other",
        status=status,
        priority=priority,
        estimated_effort_minutes=effort,
        notes=(form.get("notes") or "").strip() or None,
        goal=goal,
    )
    db.session.add(idea)
    return idea


def update_status(idea, status):
    if status not in IDEA_STATUSES:
        raise ValueError("Invalid idea status.")
    idea.status = status


def convert_idea(idea, target_type):
    if idea.status != "accepted":
        raise ValueError("Review and accept an idea before converting it.")
    if target_type == "task":
        from .task_service import create_task
        task = create_task({
            "title": idea.title,
            "description": idea.description or "",
            "category": idea.category,
            "priority": idea.priority,
            "status": "inbox",
            "goal_id": str(idea.goal_id or ""),
        })
        idea.converted_task = task
    elif target_type == "project":
        from .project_service import create_project
        project = create_project({
            "title": idea.title,
            "description": idea.description or "",
            "category": idea.category,
            "priority": idea.priority,
            "status": "planning",
            "goal_id": str(idea.goal_id or ""),
        })
        idea.converted_project = project
    else:
        raise ValueError("Unsupported idea conversion.")
    idea.status = "converted"
    return idea
