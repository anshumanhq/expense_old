from datetime import date, timedelta
from flask import Blueprint, render_template
from ..models import Goal, JournalEntry, Project, Task
from ..models import AcademicYear
from ..services import academic_service, analytics_service
from ..services.accounting_service import totals
from ..services.filter_service import build_transaction_query, parse_filters

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def index():
    filters = parse_filters({"period": "this_month"})
    dash = analytics_service.build_dashboard(filters)
    today = date.today()
    today_filters = parse_filters({"period": "today"})
    today_query, _, _ = build_transaction_query(today_filters)
    today_totals = totals(today_query)
    today_tasks = Task.query.filter_by(due_date=today).order_by(Task.priority, Task.id).all()
    active_goals = Goal.query.filter_by(status="active").order_by(Goal.target_date, Goal.id).all()
    active_projects = Project.query.filter(
        Project.status.in_(("planning", "active", "on_hold"))
    ).order_by(Project.target_date, Project.id).all()
    recent_journal = (
        JournalEntry.query.filter(JournalEntry.entry_date == today)
        .order_by(JournalEntry.id.desc())
        .all()
    )
    active_academic_year = AcademicYear.query.filter_by(is_active=True).first()
    academic_summary = (
        academic_service.year_summary(active_academic_year)
        if active_academic_year else None
    )
    upcoming_exams = (
        academic_service.upcoming_exams(active_academic_year)
        if active_academic_year else []
    )
    upcoming_projects = [
        project for project in active_projects
        if project.target_date and today <= project.target_date <= today + timedelta(days=7)
    ]
    return render_template(
        "dashboard.html",
        dash=dash,
        empty=dash["totals"]["total_count"] == 0,
        today=today,
        today_totals=today_totals,
        today_tasks=today_tasks,
        active_goals=active_goals,
        active_projects=active_projects,
        recent_journal=recent_journal,
        upcoming_projects=upcoming_projects,
        active_academic_year=active_academic_year,
        academic_summary=academic_summary,
        upcoming_exams=upcoming_exams,
    )