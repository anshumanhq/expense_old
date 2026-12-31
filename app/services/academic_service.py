from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import func

from ..extensions import db
from ..models import (
    AcademicExam, AcademicYear, Semester, StudySession, Subject, SyllabusChapter,
    SyllabusTopic, SyllabusUnit,
)
from ..utils.clock import utcnow_naive


TOPIC_STATUSES = {"not_started", "in_progress", "completed", "revised", "needs_improvement"}


def create_academic_year(form):
    name = _required_text(form.get("name"), "Academic year name", 120)
    if AcademicYear.query.filter(func.lower(AcademicYear.name) == name.lower()).first():
        raise ValueError("An academic year with that name already exists.")
    start = _parse_date(form.get("start_date"), "start date", required=True)
    end = _parse_date(form.get("end_date"), "end date", required=True)
    if end < start:
        raise ValueError("Academic year end date cannot be before its start date.")
    year = AcademicYear(
        name=name,
        institution=_optional_text(form.get("institution"), 160),
        degree=_optional_text(form.get("degree"), 120),
        branch=_optional_text(form.get("branch"), 120),
        start_date=start,
        end_date=end,
        is_active=not AcademicYear.query.filter_by(is_active=True).first(),
    )
    db.session.add(year)
    db.session.flush()
    return year


def set_active_year(year):
    for current in AcademicYear.query.filter_by(is_active=True).all():
        current.is_active = current.id == year.id
    year.is_active = True
    return year


def create_semester(year, form):
    name = _required_text(form.get("name"), "Semester name", 80)
    sequence = _positive_int(form.get("sequence"), "Semester number")
    if Semester.query.filter_by(academic_year_id=year.id, sequence=sequence).first():
        raise ValueError("That semester number already exists in this academic year.")
    start = _parse_date(form.get("start_date"), "semester start date")
    end = _parse_date(form.get("end_date"), "semester end date")
    if start and end and end < start:
        raise ValueError("Semester end date cannot be before its start date.")
    if start and not year.start_date <= start <= year.end_date:
        raise ValueError("Semester start date must fall within its academic year.")
    if end and not year.start_date <= end <= year.end_date:
        raise ValueError("Semester end date must fall within its academic year.")
    semester = Semester(
        academic_year=year,
        name=name,
        sequence=sequence,
        start_date=start,
        end_date=end,
    )
    db.session.add(semester)
    return semester


def create_subject(semester, form):
    name = _required_text(form.get("name"), "Subject name", 160)
    if Subject.query.filter_by(semester_id=semester.id, name=name).first():
        raise ValueError("That subject already exists in this semester.")
    code = _optional_text(form.get("code"), 40)
    credits = _parse_decimal(form.get("credits"), "credits", minimum=Decimal("0"))
    subject = Subject(
        semester=semester,
        name=name,
        code=code,
        teacher=_optional_text(form.get("teacher"), 120),
        credits=credits,
    )
    db.session.add(subject)
    return subject


def create_unit(subject, form):
    title = _required_text(form.get("title"), "Unit title", 160)
    position = _optional_positive_int(form.get("position"), "unit number")
    if position is None:
        position = max((unit.position for unit in subject.units), default=0) + 1
    unit = SyllabusUnit(subject=subject, title=title, position=position)
    db.session.add(unit)
    return unit


def create_topic(chapter, form):
    title = _required_text(form.get("title"), "Topic title", 200)
    position = _optional_positive_int(form.get("position"), "topic number")
    if position is None:
        position = max((topic.position for topic in chapter.topics), default=0) + 1
    estimated_minutes = _optional_positive_int(
        form.get("estimated_minutes"), "estimated study minutes"
    )
    topic = SyllabusTopic(
        chapter=chapter,
        title=title,
        position=position,
        notes=_optional_text(form.get("notes")),
        estimated_minutes=estimated_minutes,
    )
    db.session.add(topic)
    return topic


def create_chapter(unit, form):
    title = _required_text(form.get("title"), "Chapter title", 160)
    position = _optional_positive_int(form.get("position"), "chapter number")
    if position is None:
        position = max((chapter.position for chapter in unit.chapters), default=0) + 1
    chapter = SyllabusChapter(unit=unit, title=title, position=position)
    db.session.add(chapter)
    return chapter


def update_topic(topic, form):
    status = form.get("status")
    if status not in TOPIC_STATUSES:
        raise ValueError("Invalid syllabus topic status.")
    confidence = _optional_scale(form.get("confidence"), "confidence")
    difficulty = _optional_scale(form.get("difficulty"), "difficulty")
    topic.status = status
    topic.confidence = confidence
    topic.difficulty = difficulty
    if "notes" in form:
        topic.notes = _optional_text(form.get("notes"))
    now = utcnow_naive()
    if status in {"completed", "revised"} and topic.completed_at is None:
        topic.completed_at = now
    if status == "revised":
        topic.revised_at = now
    return topic


def create_study_session(subject, form):
    start = _parse_datetime(form.get("start_at"), "start time", required=True)
    end = _parse_datetime(form.get("end_at"), "end time", required=True)
    seconds = (end - start).total_seconds()
    duration = int(seconds // 60)
    if duration <= 0:
        raise ValueError("Study session must last at least one full minute.")
    topic = None
    raw_topic_id = form.get("topic_id")
    if raw_topic_id:
        try:
            topic_id = int(raw_topic_id)
        except (TypeError, ValueError):
            raise ValueError("Invalid topic.") from None
        topic = db.session.get(SyllabusTopic, topic_id)
        if topic is None or topic.chapter.unit.subject_id != subject.id:
            raise ValueError("Selected topic does not belong to this subject.")
    session = StudySession(
        subject=subject,
        topic=topic,
        start_at=start,
        end_at=end,
        duration_minutes=duration,
        study_method=_optional_text(form.get("study_method"), 80),
        notes=_optional_text(form.get("notes")),
        productivity=_optional_scale(form.get("productivity"), "productivity"),
    )
    db.session.add(session)
    return session


def create_exam(subject, form):
    name = _required_text(form.get("name"), "Assessment name", 160)
    exam_date = _parse_date(form.get("exam_date"), "assessment date", required=True)
    maximum = _parse_decimal(
        form.get("maximum_marks"), "maximum marks", required=True, minimum=Decimal("0.01")
    )
    obtained = _parse_decimal(
        form.get("obtained_marks"), "obtained marks", minimum=Decimal("0")
    )
    if obtained is not None and obtained > maximum:
        raise ValueError("Obtained marks cannot exceed maximum marks.")
    exam = AcademicExam(
        subject=subject,
        name=name,
        assessment_type=_required_text(form.get("assessment_type") or "exam", "Assessment type", 40),
        exam_date=exam_date,
        maximum_marks=maximum,
        obtained_marks=obtained,
        notes=_optional_text(form.get("notes")),
    )
    db.session.add(exam)
    return exam


def update_exam_result(exam, value):
    obtained = _parse_decimal(value, "obtained marks", minimum=Decimal("0"))
    if obtained is not None and obtained > exam.maximum_marks:
        raise ValueError("Obtained marks cannot exceed maximum marks.")
    exam.obtained_marks = obtained
    return exam


def syllabus_progress(subject):
    topics = [
        topic
        for unit in subject.units
        for chapter in unit.chapters
        for topic in chapter.topics
    ]
    if not topics:
        return {"completed": 0, "total": 0, "percent": 0}
    completed = sum(topic.status in {"completed", "revised"} for topic in topics)
    return {"completed": completed, "total": len(topics), "percent": round(completed * 100 / len(topics))}


def study_minutes(subject):
    return (
        db.session.query(func.coalesce(func.sum(StudySession.duration_minutes), 0))
        .filter(StudySession.subject_id == subject.id)
        .scalar()
    )


def year_summary(year):
    subjects = [
        subject for semester in year.semesters for subject in semester.subjects
    ]
    topic_counts = [syllabus_progress(subject) for subject in subjects]
    total_topics = sum(item["total"] for item in topic_counts)
    completed_topics = sum(item["completed"] for item in topic_counts)
    subject_ids = [subject.id for subject in subjects]
    minutes = 0
    if subject_ids:
        minutes = (
            db.session.query(func.coalesce(func.sum(StudySession.duration_minutes), 0))
            .filter(StudySession.subject_id.in_(subject_ids))
            .scalar()
        )
    subject_summaries = []
    for subject in subjects:
        progress = syllabus_progress(subject)
        topics = [
            topic
            for unit in subject.units
            for chapter in unit.chapters
            for topic in chapter.topics
        ]
        confidence_values = [topic.confidence for topic in topics if topic.confidence is not None]
        subject_summaries.append({
            "subject": subject,
            "progress": progress,
            "study_minutes": study_minutes(subject),
            "average_confidence": (
                round(sum(confidence_values) / len(confidence_values), 1)
                if confidence_values else None
            ),
            "weak_topics": sum(
                topic.status == "needs_improvement"
                or (topic.confidence is not None and topic.confidence <= 2)
                for topic in topics
            ),
        })
    return {
        "subjects": len(subjects),
        "topics": total_topics,
        "completed_topics": completed_topics,
        "progress_percent": (
            round(completed_topics * 100 / total_topics) if total_topics else 0
        ),
        "study_minutes": minutes,
        "subject_summaries": subject_summaries,
    }


def upcoming_exams(year=None, limit=5):
    today = date.today()
    query = AcademicExam.query.filter(AcademicExam.exam_date >= today)
    if year is not None:
        query = query.join(Subject).join(Semester).filter(
            Semester.academic_year_id == year.id
        )
    return query.order_by(AcademicExam.exam_date, AcademicExam.id).limit(limit).all()


def _required_text(value, label, max_length):
    text = (value or "").strip()
    if not text:
        raise ValueError(f"{label} is required.")
    if len(text) > max_length:
        raise ValueError(f"{label} must be {max_length} characters or fewer.")
    return text


def _optional_text(value, max_length=None):
    text = (value or "").strip()
    if not text:
        return None
    if max_length and len(text) > max_length:
        raise ValueError(f"Text must be {max_length} characters or fewer.")
    return text


def _parse_date(value, label, required=False):
    if not value:
        if required:
            raise ValueError(f"{label.title()} is required.")
        return None
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None


def _parse_datetime(value, label, required=False):
    if not value:
        if required:
            raise ValueError(f"{label.title()} is required.")
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None
    if parsed.tzinfo is not None:
        raise ValueError(f"{label.title()} must use local time without a timezone.")
    return parsed


def _positive_int(value, label):
    parsed = _optional_positive_int(value, label)
    if parsed is None:
        raise ValueError(f"{label.title()} is required.")
    return parsed


def _optional_positive_int(value, label):
    if value in (None, ""):
        return None
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None
    if parsed <= 0:
        raise ValueError(f"{label.title()} must be greater than zero.")
    return parsed


def _optional_scale(value, label):
    if value in (None, ""):
        return None
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None
    if not 1 <= parsed <= 5:
        raise ValueError(f"{label.title()} must be between 1 and 5.")
    return parsed


def _parse_decimal(value, label, required=False, minimum=None):
    if value in (None, ""):
        if required:
            raise ValueError(f"{label.title()} is required.")
        return None
    try:
        parsed = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid {label}.") from None
    if not parsed.is_finite() or (minimum is not None and parsed < minimum):
        raise ValueError(f"Invalid {label}.")
    return parsed
