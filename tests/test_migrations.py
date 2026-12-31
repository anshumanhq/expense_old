import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from datetime import date
from pathlib import Path

from app import create_app
from app.extensions import db
from app.config import TestingConfig
from app.models import Category, Transaction


REPO_ROOT = Path(__file__).resolve().parent.parent
PERSONAL_TABLES = {
    "goals", "goal_changes", "projects", "project_milestones", "project_changes",
    "tasks", "task_dependencies", "task_changes", "journal_entries", "ideas",
    "academic_years", "semesters", "subjects", "syllabus_units", "syllabus_chapters", "syllabus_topics",
    "study_sessions", "academic_exams",
}
LEGACY_TABLES = {"categories", "transactions", "budgets", "app_settings"}


def _upgrade(database):
    environment = os.environ.copy()
    environment.update({
        "APP_ENV": "production",
        "SECRET_KEY": "test-only-production-secret-key-for-tests",
        "DATABASE_URL": f"sqlite:///{database}",
    })
    return subprocess.run(
        [sys.executable, "-m", "flask", "--app", "run.py", "db", "upgrade"],
        cwd=REPO_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


def _tables(connection):
    return {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }


def test_migrations_bootstrap_a_fresh_database(tmp_path):
    database = tmp_path / "fresh.db"

    result = _upgrade(database)
    assert result.returncode == 0, result.stderr
    environment = os.environ.copy()
    environment.update({
        "APP_ENV": "production",
        "SECRET_KEY": "test-only-production-secret-key-for-tests",
        "DATABASE_URL": f"sqlite:///{database}",
    })
    seed = subprocess.run(
        [sys.executable, "-m", "flask", "--app", "run.py", "seed-default-categories"],
        cwd=REPO_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    assert seed.returncode == 0, seed.stderr

    with closing(sqlite3.connect(database)) as connection:
        assert LEGACY_TABLES | PERSONAL_TABLES <= _tables(connection)
        assert connection.execute("SELECT version_num FROM alembic_version").fetchone()[0]
        assert connection.execute("SELECT COUNT(*) FROM categories").fetchone()[0] > 0


def test_migration_verifies_and_preserves_existing_financial_records(tmp_path):
    database = tmp_path / "legacy.db"

    class LegacyConfig(TestingConfig):
        AUTO_CREATE_SCHEMA = False
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{database}"

    app = create_app(LegacyConfig)
    with app.app_context():
        legacy = [db.metadata.tables[name] for name in LEGACY_TABLES]
        db.metadata.create_all(db.engine, tables=legacy)
        category = Category(name="Food", type="expense")
        db.session.add(category)
        db.session.flush()
        db.session.add(Transaction(
            id=7,
            transaction_date=date(2026, 10, 5),
            amount_paise=12345,
            transaction_type="debit",
            description="Legacy row",
            category_id=category.id,
        ))
        db.session.commit()
        db.session.remove()
        db.engine.dispose()

    result = _upgrade(database)
    assert result.returncode == 0, result.stderr

    with closing(sqlite3.connect(database)) as connection:
        assert connection.execute(
            "SELECT id, amount_paise, description FROM transactions"
        ).fetchall() == [(7, 12345, "Legacy row")]
        assert PERSONAL_TABLES <= _tables(connection)


def test_partial_legacy_schema_is_rejected_without_creating_personal_tables(tmp_path):
    database = tmp_path / "partial.db"
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("CREATE TABLE transactions (id INTEGER PRIMARY KEY)")
        connection.execute("INSERT INTO transactions (id) VALUES (9)")
        connection.commit()

    result = _upgrade(database)
    assert result.returncode != 0
    assert "Legacy finance schema is partial" in result.stderr

    with closing(sqlite3.connect(database)) as connection:
        assert connection.execute("SELECT id FROM transactions").fetchall() == [(9,)]
        assert not PERSONAL_TABLES & _tables(connection)
