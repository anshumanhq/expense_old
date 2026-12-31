from datetime import date, datetime, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import (
    AcademicExam, AcademicYear, Semester, Subject, SyllabusChapter, SyllabusTopic, SyllabusUnit,
)
from ..services import academic_service


bp = Blueprint("academics", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            academic_service.create_academic_year(request.form)
            db.session.commit()
            flash("Academic year created.", "success")
            return redirect(url_for("academics.index"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    years = AcademicYear.query.order_by(AcademicYear.start_date.desc()).all()
    summaries = {year.id: academic_service.year_summary(year) for year in years}
    return render_template("academics.html", years=years, summaries=summaries)


@bp.post("/years/<int:year_id>/activate")
def activate_year(year_id):
    year = db.session.get(AcademicYear, year_id)
    if year is None:
        return render_template("error.html", code=404, message="Academic year not found."), 404
    academic_service.set_active_year(year)
    db.session.commit()
    flash(f"{year.name} is now the active academic year.", "success")
    return redirect(url_for("academics.index"))


@bp.route("/years/<int:year_id>", methods=["GET", "POST"])
def year_detail(year_id):
    year = db.session.get(AcademicYear, year_id)
    if year is None:
        return render_template("error.html", code=404, message="Academic year not found."), 404
    if request.method == "POST":
        try:
            academic_service.create_semester(year, request.form)
            db.session.commit()
            flash("Semester added.", "success")
            return redirect(url_for("academics.year_detail", year_id=year.id))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
            year = db.session.get(AcademicYear, year_id)
    return render_template(
        "academic_year.html",
        year=year,
        summary=academic_service.year_summary(year),
    )


@bp.route("/semesters/<int:semester_id>", methods=["GET", "POST"])
def semester_detail(semester_id):
    semester = db.session.get(Semester, semester_id)
    if semester is None:
        return render_template("error.html", code=404, message="Semester not found."), 404
    if request.method == "POST":
        try:
            academic_service.create_subject(semester, request.form)
            db.session.commit()
            flash("Subject added.", "success")
            return redirect(url_for("academics.semester_detail", semester_id=semester.id))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
            semester = db.session.get(Semester, semester_id)
    return render_template("academic_semester.html", semester=semester)


@bp.route("/subjects/<int:subject_id>", methods=["GET", "POST"])
def subject_detail(subject_id):
    subject = db.session.get(Subject, subject_id)
    if subject is None:
        return render_template("error.html", code=404, message="Subject not found."), 404
    if request.method == "POST":
        action = request.form.get("action")
        try:
            if action == "create_unit":
                academic_service.create_unit(subject, request.form)
            elif action == "create_session":
                academic_service.create_study_session(subject, request.form)
            elif action == "create_exam":
                academic_service.create_exam(subject, request.form)
            else:
                raise ValueError("Invalid academic action.")
            db.session.commit()
            flash("Academic record saved.", "success")
            return redirect(url_for("academics.subject_detail", subject_id=subject.id))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
            subject = db.session.get(Subject, subject_id)
    sessions = sorted(
        subject.study_sessions, key=lambda item: item.start_at, reverse=True
    )[:50]
    return render_template(
        "academic_subject.html",
        subject=subject,
        progress=academic_service.syllabus_progress(subject),
        study_minutes=academic_service.study_minutes(subject),
        sessions=sessions,
        now_value=datetime.now().replace(second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M"),
        topic_statuses=sorted(academic_service.TOPIC_STATUSES),
    )


@bp.post("/units/<int:unit_id>/chapters")
def create_chapter(unit_id):
    unit = db.session.get(SyllabusUnit, unit_id)
    if unit is None:
        return render_template("error.html", code=404, message="Syllabus unit not found."), 404
    try:
        academic_service.create_chapter(unit, request.form)
        db.session.commit()
        flash("Chapter added.", "success")
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    return redirect(url_for("academics.subject_detail", subject_id=unit.subject_id))


@bp.post("/chapters/<int:chapter_id>/topics")
def create_topic(chapter_id):
    chapter = db.session.get(SyllabusChapter, chapter_id)
    if chapter is None:
        return render_template("error.html", code=404, message="Syllabus chapter not found."), 404
    try:
        academic_service.create_topic(chapter, request.form)
        db.session.commit()
        flash("Topic added.", "success")
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    return redirect(url_for("academics.subject_detail", subject_id=chapter.unit.subject_id))


@bp.post("/topics/<int:topic_id>/progress")
def update_topic(topic_id):
    topic = db.session.get(SyllabusTopic, topic_id)
    if topic is None:
        return render_template("error.html", code=404, message="Syllabus topic not found."), 404
    subject_id = topic.chapter.unit.subject_id
    try:
        academic_service.update_topic(topic, request.form)
        db.session.commit()
        flash("Syllabus progress updated.", "success")
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    return redirect(url_for("academics.subject_detail", subject_id=subject_id))


@bp.post("/exams/<int:exam_id>/result")
def update_exam_result(exam_id):
    exam = db.session.get(AcademicExam, exam_id)
    if exam is None:
        return render_template("error.html", code=404, message="Assessment not found."), 404
    try:
        academic_service.update_exam_result(exam, request.form.get("obtained_marks"))
        db.session.commit()
        flash("Assessment result saved.", "success")
    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")
    return redirect(url_for("academics.subject_detail", subject_id=exam.subject_id))


@bp.get("/calendar")
def calendar():
    start = date.today()
    end = start + timedelta(days=30)
    exams = (
        AcademicExam.query.filter(
            AcademicExam.exam_date >= start,
            AcademicExam.exam_date <= end,
        )
        .order_by(AcademicExam.exam_date, AcademicExam.id)
        .all()
    )
    return render_template("academic_calendar.html", exams=exams, today=start)
