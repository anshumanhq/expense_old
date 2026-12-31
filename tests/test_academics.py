from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

from app.extensions import db
from app.models import (
    AcademicExam, AcademicYear,
)
from app.services import academic_service


def _academic_tree():
    year = academic_service.create_academic_year({
        "name": "Academic 2026",
        "start_date": "2026-01-01",
        "end_date": "2026-12-31",
    })
    db.session.flush()
    semester = academic_service.create_semester(year, {
        "name": "Semester 1",
        "sequence": "1",
        "start_date": "2026-02-01",
        "end_date": "2026-06-30",
    })
    db.session.flush()
    subject = academic_service.create_subject(semester, {
        "name": "Physics",
        "credits": "4.00",
    })
    db.session.flush()
    unit = academic_service.create_unit(subject, {"title": "Mechanics"})
    db.session.flush()
    chapter = academic_service.create_chapter(unit, {"title": "Motion"})
    db.session.flush()
    topics = [
        academic_service.create_topic(chapter, {"title": title})
        for title in ("Motion", "Forces", "Energy")
    ]
    db.session.flush()
    return year, semester, subject, unit, topics


def test_syllabus_progress_uses_equal_topic_weights_and_year_summary(app):
    with app.app_context():
        year, _semester, subject, _unit, topics = _academic_tree()
        academic_service.update_topic(topics[0], {"status": "completed"})
        academic_service.update_topic(topics[1], {"status": "revised"})
        db.session.commit()

        progress = academic_service.syllabus_progress(subject)
        summary = academic_service.year_summary(year)
        assert progress == {"completed": 2, "total": 3, "percent": 67}
        assert summary["progress_percent"] == 67
        assert summary["completed_topics"] == 2
        assert summary["study_minutes"] == 0


def test_study_sessions_validate_subject_topic_and_record_exact_duration(app):
    with app.app_context():
        _year, _semester, subject, _unit, topics = _academic_tree()
        start = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
        end = start + timedelta(minutes=90)
        session = academic_service.create_study_session(subject, {
            "start_at": start.isoformat(timespec="minutes"),
            "end_at": end.isoformat(timespec="minutes"),
            "topic_id": str(topics[0].id),
            "productivity": "4",
            "study_method": "Problems",
        })
        db.session.commit()
        assert session.duration_minutes == 90
        assert academic_service.study_minutes(subject) == 90

        with pytest.raises(ValueError, match="must last"):
            academic_service.create_study_session(subject, {
                "start_at": start.isoformat(timespec="minutes"),
                "end_at": start.isoformat(timespec="minutes"),
            })
        with pytest.raises(ValueError, match="timezone"):
            academic_service.create_study_session(subject, {
                "start_at": "2026-05-01T09:00+05:30",
                "end_at": "2026-05-01T10:00+05:30",
            })


def test_assessments_validate_marks_and_active_year_switch(app):
    with app.app_context():
        year, _semester, subject, _unit, _topics = _academic_tree()
        other = academic_service.create_academic_year({
            "name": "Academic 2027",
            "start_date": "2027-01-01",
            "end_date": "2027-12-31",
        })
        academic_service.set_active_year(other)
        with pytest.raises(ValueError, match="cannot exceed"):
            academic_service.create_exam(subject, {
                "name": "Midterm",
                "exam_date": date.today().isoformat(),
                "maximum_marks": "50",
                "obtained_marks": "51",
            })
        exam = academic_service.create_exam(subject, {
            "name": "Midterm",
            "exam_date": date.today().isoformat(),
            "maximum_marks": "50",
            "obtained_marks": "42.50",
        })
        db.session.commit()
        assert exam.maximum_marks == Decimal("50.00")
        assert exam.obtained_marks == Decimal("42.50")
        assert year.is_active is False
        assert AcademicYear.query.filter_by(is_active=True).one().id == other.id
        assert AcademicExam.query.count() == 1


def test_academic_pages_render_and_topic_status_rejects_invalid_value(client, app):
    response = client.get("/academics/")
    assert response.status_code == 200
    with app.app_context():
        year, semester, subject, _unit, topics = _academic_tree()
        db.session.commit()
        topic_id = topics[0].id
        year_id, semester_id, subject_id = year.id, semester.id, subject.id
    for path in (
        f"/academics/years/{year_id}",
        f"/academics/semesters/{semester_id}",
        f"/academics/subjects/{subject_id}",
        "/academics/calendar",
        "/",
    ):
        assert client.get(path).status_code == 200, path
    response = client.post(
        f"/academics/topics/{topic_id}/progress",
        data={"status": "invented"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Invalid syllabus topic status" in response.data
