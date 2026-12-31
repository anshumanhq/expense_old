import sqlite3
from contextlib import closing

import pytest

from scripts.backup import backup_database
from scripts.restore import restore_database, validate_database


def _create_database(path, amount_paise):
    with closing(sqlite3.connect(path)) as connection:
        connection.execute(
            "CREATE TABLE transactions ("
            "id INTEGER PRIMARY KEY, transaction_date TEXT NOT NULL, "
            "amount_paise INTEGER NOT NULL, transaction_type TEXT NOT NULL, "
            "description TEXT NOT NULL)"
        )
        connection.execute(
            "INSERT INTO transactions "
            "(transaction_date, amount_paise, transaction_type, description) "
            "VALUES ('2026-10-05', ?, 'debit', 'Test')",
            (amount_paise,),
        )
        connection.commit()


def _amount(path):
    with closing(sqlite3.connect(path)) as connection:
        return connection.execute(
            "SELECT amount_paise FROM transactions"
        ).fetchone()[0]


def test_online_backup_is_openable_and_validated(tmp_path):
    source = tmp_path / "source.db"
    target = tmp_path / "backup.db"
    _create_database(source, 1250)

    assert backup_database(source, target) == target
    assert validate_database(target)
    assert _amount(target) == 1250


def test_restore_creates_recovery_backup_before_replacing_database(tmp_path):
    source = tmp_path / "source.db"
    active = tmp_path / "instance" / "expense_tracker.db"
    _create_database(source, 2500)
    active.parent.mkdir()
    _create_database(active, 1000)

    restored, recovery = restore_database(source, active)

    assert restored == active
    assert recovery is not None and recovery.is_file()
    assert _amount(active) == 2500
    assert _amount(recovery) == 1000


def test_invalid_restore_source_leaves_active_database_unchanged(tmp_path):
    source = tmp_path / "invalid.db"
    active = tmp_path / "expense_tracker.db"
    source.write_text("not a sqlite database")
    _create_database(active, 1000)

    with pytest.raises(sqlite3.DatabaseError):
        restore_database(source, active)

    assert _amount(active) == 1000
