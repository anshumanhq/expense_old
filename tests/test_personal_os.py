import json
from datetime import date

import pytest

from app.extensions import db
from app.models import Goal, GoalChange, Idea, JournalEntry, Project, ProjectChange, Task, TaskChange
from app.services import goal_service, idea_service, journal_service, project_service, task_service


def _goal_form(**overrides):
    form = {
        "title": "Finish the degree",
        "category": "academic",
        "timeframe": "annual",
        "status": "active",
        "priority": "high",
        "progress": "0",
        "success_criteria": "Complete the academic year",
    }
    form.update(overrides)
    return form


def test_active_annual_goal_is_locked_and_changes_are_audited(app):
    with app.app_context():
        goal = goal_service.create_goal(_goal_form())
        db.session.commit()
        goal_id = goal.id
        assert goal.is_locked is True
        assert len(goal.change_history) == 1

        with pytest.raises(ValueError, match="explicit confirmation"):
            goal_service.update_goal(
                goal,
                _goal_form(title="Replace everything", progress="10"),
            )
        assert goal.title == "Finish the degree"

        goal_service.update_goal(
            goal,
            _goal_form(
                title="Complete the degree",
                progress="10",
                confirm_goal_change="1",
                change_reason="User reviewed the annual plan.",
            ),
        )
        db.session.commit()

        updated = db.session.get(Goal, goal_id)
        changes = GoalChange.query.filter_by(goal_id=goal_id).order_by(GoalChange.id).all()
        assert updated.title == "Complete the degree"
        assert updated.is_locked is True
        assert len(changes) == 2
        assert json.loads(changes[-1].old_values)["title"] == "Finish the degree"
        assert changes[-1].reason == "User reviewed the annual plan."


def test_goal_hierarchy_rejects_incompatible_parent(app):
    with app.app_context():
        parent = goal_service.create_goal(_goal_form(status="draft"))
        db.session.flush()
        child = goal_service.create_goal(
            _goal_form(
                title="Quarterly milestone",
                timeframe="quarterly",
                status="draft",
                parent_goal_id=str(parent.id),
            )
        )
        db.session.commit()
        with pytest.raises(ValueError, match="incompatible timeframe"):
            goal_service.update_goal(
                parent,
                _goal_form(parent_goal_id=str(child.id), status="draft"),
            )


def test_task_dependencies_reject_cycles_and_keep_history(app):
    with app.app_context():
        first = task_service.create_task({"title": "First"})
        second = task_service.create_task({"title": "Second"})
        db.session.flush()
        task_service.add_dependency(first, second)
        db.session.commit()

        with pytest.raises(ValueError, match="cycle"):
            task_service.add_dependency(second, first)

        with pytest.raises(ValueError, match="dependency tasks"):
            task_service.update_task_status(first, "completed")
        task_service.update_task_status(second, "completed")
        task_service.update_task_status(first, "completed")
        db.session.commit()
        assert TaskChange.query.filter_by(task_id=first.id).count() == 2
        assert first.completed_at is not None


def test_project_milestone_progress_is_calculated_and_recorded(app):
    with app.app_context():
        project = project_service.create_project({"title": "Portfolio", "status": "active"})
        first = project_service.add_milestone(project, {"title": "Plan"})
        project_service.add_milestone(project, {"title": "Build"})
        db.session.commit()

        project_service.set_milestone_completed(first, True)
        db.session.commit()
        assert project.progress == 50
        assert ProjectChange.query.filter_by(project_id=project.id).count() == 2


def test_multiple_journal_entries_and_idea_conversion_are_explicit(app):
    with app.app_context():
        day = date(2026, 10, 5)
        journal_service.create_entry(
            {"entry_date": day.isoformat(), "body": "Studied the planned topic."}
        )
        journal_service.create_entry(
            {"entry_date": day.isoformat(), "body": "Finished a separate task."}
        )
        idea = idea_service.create_idea({
            "title": "Build a syllabus analyser",
            "description": "A tool for topics and revisions.",
            "status": "accepted",
        })
        db.session.commit()
        idea_id = idea.id

        idea_service.convert_idea(idea, "task")
        db.session.commit()

        converted = db.session.get(Idea, idea_id)
        assert JournalEntry.query.filter_by(entry_date=day).count() == 2
        assert converted.status == "converted"
        assert converted.converted_task.title == "Build a syllabus analyser"
        assert Task.query.filter_by(title="Build a syllabus analyser").count() == 1


def test_personal_os_pages_and_dashboard_render(client):
    for path in ("/", "/goals/", "/projects/", "/tasks/", "/journal/", "/ideas/"):
        response = client.get(path)
        assert response.status_code == 200, path
