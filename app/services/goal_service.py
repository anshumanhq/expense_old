import json
from datetime import date

from ..extensions import db
from ..models import Goal, GoalChange


GOAL_CATEGORIES = {
    "academic", "career", "technical", "financial", "project",
    "personal", "health", "other",
}
GOAL_TIMEFRAMES = {"annual", "quarterly", "monthly", "short_term"}
GOAL_STATUSES = {"draft", "active", "paused", "completed", "cancelled", "archived"}
GOAL_PRIORITIES = {"low", "medium", "high"}
PARENT_TIMEFRAMES = {
    "quarterly": "annual",
    "monthly": "quarterly",
    "short_term": "monthly",
}
PROTECTED_FIELDS = {"title", "timeframe", "target_date", "success_criteria"}


def create_goal(form):
    values = _parse_goal(form)
    parent = _get_parent(values.pop("parent_goal_id"))
    if parent and PARENT_TIMEFRAMES.get(values["timeframe"]) != parent.timeframe:
        raise ValueError("The selected parent goal has an incompatible timeframe.")
    goal = Goal(**values, parent=parent)
    goal.is_locked = goal.timeframe == "annual" and goal.status == "active"
    db.session.add(goal)
    db.session.flush()
    db.session.add(
        GoalChange(
            goal_id=goal.id,
            change_type="created",
            old_values="{}",
            new_values=_snapshot_json(goal),
            reason="Goal created by user.",
        )
    )
    return goal


def update_goal(goal, form):
    values = _parse_goal(form)
    parent = _get_parent(values.pop("parent_goal_id"))
    if parent and PARENT_TIMEFRAMES.get(values["timeframe"]) != parent.timeframe:
        raise ValueError("The selected parent goal has an incompatible timeframe.")
    if parent and parent.id == goal.id:
        raise ValueError("A goal cannot be its own parent.")
    if parent and _is_descendant(goal, parent):
        raise ValueError("Goal hierarchy cannot contain a cycle.")

    old_snapshot = _snapshot(goal)
    protected_changed = any(
        getattr(goal, field) != values[field]
        for field in PROTECTED_FIELDS
    )
    reason = (form.get("change_reason") or "").strip()
    if goal.is_locked and protected_changed:
        if form.get("confirm_goal_change") != "1" or not reason:
            raise ValueError(
                "Changing a locked annual goal requires explicit confirmation and a reason."
            )

    for field, value in values.items():
        setattr(goal, field, value)
    goal.parent = parent
    goal.is_locked = goal.timeframe == "annual" and goal.status == "active"
    new_snapshot = _snapshot(goal)
    if old_snapshot != new_snapshot:
        db.session.add(
            GoalChange(
                goal=goal,
                change_type="updated",
                old_values=json.dumps(old_snapshot, sort_keys=True),
                new_values=json.dumps(new_snapshot, sort_keys=True),
                reason=reason or None,
            )
        )
    return goal


def _parse_goal(form):
    title = (form.get("title") or "").strip()
    if not title:
        raise ValueError("Goal title is required.")
    if len(title) > 200:
        raise ValueError("Goal title must be 200 characters or fewer.")

    category = form.get("category", "other")
    timeframe = form.get("timeframe", "annual")
    status = form.get("status", "draft")
    priority = form.get("priority", "medium")
    if category not in GOAL_CATEGORIES:
        raise ValueError("Invalid goal category.")
    if timeframe not in GOAL_TIMEFRAMES:
        raise ValueError("Invalid goal timeframe.")
    if status not in GOAL_STATUSES:
        raise ValueError("Invalid goal status.")
    if priority not in GOAL_PRIORITIES:
        raise ValueError("Invalid goal priority.")

    raw_progress = form.get("progress", "0") or "0"
    try:
        progress = int(raw_progress)
    except (TypeError, ValueError):
        raise ValueError("Goal progress must be between 0 and 100.") from None
    if not 0 <= progress <= 100:
        raise ValueError("Goal progress must be between 0 and 100.")

    start_date = _parse_date(form.get("start_date"), "start date")
    target_date = _parse_date(form.get("target_date"), "target date")
    if start_date and target_date and target_date < start_date:
        raise ValueError("Goal target date cannot be before its start date.")

    return {
        "title": title,
        "description": (form.get("description") or "").strip() or None,
        "category": category,
        "timeframe": timeframe,
        "status": status,
        "priority": priority,
        "progress": progress,
        "start_date": start_date,
        "target_date": target_date,
        "success_criteria": (form.get("success_criteria") or "").strip() or None,
        "motivation": (form.get("motivation") or "").strip() or None,
        "parent_goal_id": _parse_id(form.get("parent_goal_id"), "parent goal"),
    }


def _parse_date(value, label):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None


def _parse_id(value, label):
    if not value:
        return None
    try:
        identifier = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None
    if identifier <= 0:
        raise ValueError(f"Invalid {label}.")
    return identifier


def _get_parent(identifier):
    if identifier is None:
        return None
    parent = db.session.get(Goal, identifier)
    if parent is None:
        raise ValueError("Parent goal does not exist.")
    return parent


def _is_descendant(goal, candidate):
    parent = candidate.parent
    while parent:
        if parent.id == goal.id:
            return True
        parent = parent.parent
    return False


def _snapshot(goal):
    return {
        "title": goal.title,
        "description": goal.description,
        "category": goal.category,
        "timeframe": goal.timeframe,
        "status": goal.status,
        "priority": goal.priority,
        "progress": goal.progress,
        "start_date": goal.start_date.isoformat() if goal.start_date else None,
        "target_date": goal.target_date.isoformat() if goal.target_date else None,
        "success_criteria": goal.success_criteria,
        "motivation": goal.motivation,
        "parent_goal_id": goal.parent_goal_id,
        "is_locked": goal.is_locked,
    }


def _snapshot_json(goal):
    return json.dumps(_snapshot(goal), sort_keys=True)
