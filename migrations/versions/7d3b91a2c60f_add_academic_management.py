"""add academic management

Revision ID: 7d3b91a2c60f
Revises: 1acde8a4e631
Create Date: 2026-12-31
"""
from alembic import op
import sqlalchemy as sa


revision = "7d3b91a2c60f"
down_revision = "1acde8a4e631"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "academic_years",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("institution", sa.String(length=160), nullable=True),
        sa.Column("degree", sa.String(length=120), nullable=True),
        sa.Column("branch", sa.String(length=120), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_table(
        "semesters",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("academic_year_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("sequence", sa.Integer(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("sequence > 0", name="ck_semester_sequence_positive"),
        sa.ForeignKeyConstraint(["academic_year_id"], ["academic_years.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("academic_year_id", "sequence", name="uq_semester_year_sequence"),
    )
    op.create_index("ix_semesters_academic_year_id", "semesters", ["academic_year_id"])

    op.create_table(
        "subjects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("semester_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("code", sa.String(length=40), nullable=True),
        sa.Column("teacher", sa.String(length=120), nullable=True),
        sa.Column("credits", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "credits IS NULL OR credits >= 0", name="ck_subject_credits_nonnegative"
        ),
        sa.ForeignKeyConstraint(["semester_id"], ["semesters.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("semester_id", "name", name="uq_subject_semester_name"),
    )
    op.create_index("ix_subjects_semester_id", "subjects", ["semester_id"])

    op.create_table(
        "syllabus_units",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("subject_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("position", sa.Integer(), server_default="1", nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("position > 0", name="ck_syllabus_unit_position_positive"),
        sa.ForeignKeyConstraint(["subject_id"], ["subjects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_syllabus_units_subject_id", "syllabus_units", ["subject_id"])

    op.create_table(
        "syllabus_chapters",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("unit_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("position", sa.Integer(), server_default="1", nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("position > 0", name="ck_syllabus_chapter_position_positive"),
        sa.ForeignKeyConstraint(["unit_id"], ["syllabus_units.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_syllabus_chapters_unit_id", "syllabus_chapters", ["unit_id"])

    op.create_table(
        "syllabus_topics",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("chapter_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("position", sa.Integer(), server_default="1", nullable=False),
        sa.Column(
            "status", sa.String(length=24), server_default="not_started", nullable=False
        ),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("estimated_minutes", sa.Integer(), nullable=True),
        sa.Column("confidence", sa.Integer(), nullable=True),
        sa.Column("difficulty", sa.Integer(), nullable=True),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("revised_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("position > 0", name="ck_syllabus_topic_position_positive"),
        sa.CheckConstraint(
            "estimated_minutes IS NULL OR estimated_minutes > 0",
            name="ck_syllabus_topic_estimated_minutes_positive",
        ),
        sa.CheckConstraint(
            "confidence IS NULL OR confidence BETWEEN 1 AND 5",
            name="ck_syllabus_topic_confidence_range",
        ),
        sa.CheckConstraint(
            "difficulty IS NULL OR difficulty BETWEEN 1 AND 5",
            name="ck_syllabus_topic_difficulty_range",
        ),
        sa.ForeignKeyConstraint(["chapter_id"], ["syllabus_chapters.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_syllabus_topics_chapter_id", "syllabus_topics", ["chapter_id"])

    op.create_table(
        "study_sessions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("subject_id", sa.Integer(), nullable=False),
        sa.Column("topic_id", sa.Integer(), nullable=True),
        sa.Column("start_at", sa.DateTime(), nullable=False),
        sa.Column("end_at", sa.DateTime(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("study_method", sa.String(length=80), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("productivity", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("end_at > start_at", name="ck_study_session_time_order"),
        sa.CheckConstraint(
            "duration_minutes > 0", name="ck_study_session_duration_positive"
        ),
        sa.CheckConstraint(
            "productivity IS NULL OR productivity BETWEEN 1 AND 5",
            name="ck_study_session_productivity_range",
        ),
        sa.ForeignKeyConstraint(["subject_id"], ["subjects.id"]),
        sa.ForeignKeyConstraint(["topic_id"], ["syllabus_topics.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_study_sessions_subject_id", "study_sessions", ["subject_id"])
    op.create_index("ix_study_sessions_topic_id", "study_sessions", ["topic_id"])

    op.create_table(
        "academic_exams",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("subject_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column(
            "assessment_type", sa.String(length=40), server_default="exam", nullable=False
        ),
        sa.Column("exam_date", sa.Date(), nullable=False),
        sa.Column("maximum_marks", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("obtained_marks", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "maximum_marks > 0", name="ck_academic_exam_maximum_positive"
        ),
        sa.CheckConstraint(
            "obtained_marks IS NULL OR "
            "(obtained_marks >= 0 AND obtained_marks <= maximum_marks)",
            name="ck_academic_exam_obtained_range",
        ),
        sa.ForeignKeyConstraint(["subject_id"], ["subjects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_academic_exams_subject_id", "academic_exams", ["subject_id"])
    op.create_index("ix_academic_exams_exam_date", "academic_exams", ["exam_date"])


def downgrade():
    raise RuntimeError(
        "Academic records are user-authored; export or back them up before any destructive downgrade."
    )
