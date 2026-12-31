from ..extensions import db
from ..utils.clock import utcnow_naive


class AcademicYear(db.Model):
    __tablename__ = "academic_years"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    institution = db.Column(db.String(160))
    degree = db.Column(db.String(120))
    branch = db.Column(db.String(120))
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    semesters = db.relationship(
        "Semester", backref="academic_year", order_by="Semester.sequence"
    )


class Semester(db.Model):
    __tablename__ = "semesters"

    id = db.Column(db.Integer, primary_key=True)
    academic_year_id = db.Column(
        db.Integer, db.ForeignKey("academic_years.id"), nullable=False, index=True
    )
    name = db.Column(db.String(80), nullable=False)
    sequence = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    __table_args__ = (
        db.UniqueConstraint("academic_year_id", "sequence", name="uq_semester_year_sequence"),
        db.CheckConstraint("sequence > 0", name="ck_semester_sequence_positive"),
    )

    subjects = db.relationship("Subject", backref="semester", order_by="Subject.name")


class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    semester_id = db.Column(
        db.Integer, db.ForeignKey("semesters.id"), nullable=False, index=True
    )
    name = db.Column(db.String(160), nullable=False)
    code = db.Column(db.String(40))
    teacher = db.Column(db.String(120))
    credits = db.Column(db.Numeric(5, 2))
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    __table_args__ = (
        db.UniqueConstraint("semester_id", "name", name="uq_subject_semester_name"),
        db.CheckConstraint("credits IS NULL OR credits >= 0", name="ck_subject_credits_nonnegative"),
    )

    units = db.relationship("SyllabusUnit", backref="subject", order_by="SyllabusUnit.position")
    study_sessions = db.relationship("StudySession", backref="subject")
    exams = db.relationship("AcademicExam", backref="subject", order_by="AcademicExam.exam_date")


class SyllabusUnit(db.Model):
    __tablename__ = "syllabus_units"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(
        db.Integer, db.ForeignKey("subjects.id"), nullable=False, index=True
    )
    title = db.Column(db.String(160), nullable=False)
    position = db.Column(db.Integer, nullable=False, default=1, server_default="1")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    __table_args__ = (
        db.CheckConstraint("position > 0", name="ck_syllabus_unit_position_positive"),
    )

    chapters = db.relationship(
        "SyllabusChapter", backref="unit", order_by="SyllabusChapter.position"
    )


class SyllabusChapter(db.Model):
    __tablename__ = "syllabus_chapters"

    id = db.Column(db.Integer, primary_key=True)
    unit_id = db.Column(
        db.Integer, db.ForeignKey("syllabus_units.id"), nullable=False, index=True
    )
    title = db.Column(db.String(160), nullable=False)
    position = db.Column(db.Integer, nullable=False, default=1, server_default="1")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    __table_args__ = (
        db.CheckConstraint("position > 0", name="ck_syllabus_chapter_position_positive"),
    )

    topics = db.relationship(
        "SyllabusTopic", backref="chapter", order_by="SyllabusTopic.position"
    )


class SyllabusTopic(db.Model):
    __tablename__ = "syllabus_topics"

    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(
        db.Integer, db.ForeignKey("syllabus_chapters.id"), nullable=False, index=True
    )
    title = db.Column(db.String(200), nullable=False)
    position = db.Column(db.Integer, nullable=False, default=1, server_default="1")
    status = db.Column(
        db.String(24), nullable=False, default="not_started", server_default="not_started"
    )
    notes = db.Column(db.Text)
    estimated_minutes = db.Column(db.Integer)
    confidence = db.Column(db.Integer)
    difficulty = db.Column(db.Integer)
    completed_at = db.Column(db.DateTime)
    revised_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive, onupdate=utcnow_naive)

    __table_args__ = (
        db.CheckConstraint("position > 0", name="ck_syllabus_topic_position_positive"),
        db.CheckConstraint(
            "estimated_minutes IS NULL OR estimated_minutes > 0",
            name="ck_syllabus_topic_estimated_minutes_positive",
        ),
        db.CheckConstraint(
            "confidence IS NULL OR confidence BETWEEN 1 AND 5",
            name="ck_syllabus_topic_confidence_range",
        ),
        db.CheckConstraint(
            "difficulty IS NULL OR difficulty BETWEEN 1 AND 5",
            name="ck_syllabus_topic_difficulty_range",
        ),
    )

    study_sessions = db.relationship("StudySession", backref="topic")


class StudySession(db.Model):
    __tablename__ = "study_sessions"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(
        db.Integer, db.ForeignKey("subjects.id"), nullable=False, index=True
    )
    topic_id = db.Column(
        db.Integer, db.ForeignKey("syllabus_topics.id"), nullable=True, index=True
    )
    start_at = db.Column(db.DateTime, nullable=False)
    end_at = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    study_method = db.Column(db.String(80))
    notes = db.Column(db.Text)
    productivity = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    __table_args__ = (
        db.CheckConstraint("end_at > start_at", name="ck_study_session_time_order"),
        db.CheckConstraint("duration_minutes > 0", name="ck_study_session_duration_positive"),
        db.CheckConstraint(
            "productivity IS NULL OR productivity BETWEEN 1 AND 5",
            name="ck_study_session_productivity_range",
        ),
    )


class AcademicExam(db.Model):
    __tablename__ = "academic_exams"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(
        db.Integer, db.ForeignKey("subjects.id"), nullable=False, index=True
    )
    name = db.Column(db.String(160), nullable=False)
    assessment_type = db.Column(db.String(40), nullable=False, default="exam", server_default="exam")
    exam_date = db.Column(db.Date, nullable=False, index=True)
    maximum_marks = db.Column(db.Numeric(8, 2), nullable=False)
    obtained_marks = db.Column(db.Numeric(8, 2))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    __table_args__ = (
        db.CheckConstraint("maximum_marks > 0", name="ck_academic_exam_maximum_positive"),
        db.CheckConstraint(
            "obtained_marks IS NULL OR (obtained_marks >= 0 AND obtained_marks <= maximum_marks)",
            name="ck_academic_exam_obtained_range",
        ),
    )
