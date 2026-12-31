"""Validate and safely restore a SQLite database backup."""
import argparse
import sqlite3
import sys
import uuid
from contextlib import closing
from datetime import datetime
from pathlib import Path

if __package__:
    from .backup import backup_database
else:
    from backup import backup_database


REQUIRED_TRANSACTION_COLUMNS = {
    "id", "transaction_date", "amount_paise", "transaction_type", "description",
}


def validate_database(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Database not found: {path}")
    uri = f"{path.resolve().as_uri()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        result = connection.execute("PRAGMA integrity_check").fetchone()
        if not result or result[0] != "ok":
            raise sqlite3.DatabaseError("Database integrity check failed.")
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        if "transactions" not in tables:
            raise ValueError("Database is missing the transactions table.")
        columns = {
            row[1] for row in connection.execute("PRAGMA table_info(transactions)")
        }
        missing = REQUIRED_TRANSACTION_COLUMNS - columns
        if missing:
            raise ValueError(
                f"Transactions table is missing required columns: {', '.join(sorted(missing))}"
            )
        violations = connection.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise sqlite3.IntegrityError("Database contains foreign-key violations.")
    return True


def restore_database(source_path, target_path):
    source_path = Path(source_path)
    target_path = Path(target_path)
    validate_database(source_path)
    if source_path.resolve() == target_path.resolve():
        raise ValueError("Restore source must differ from the active database.")

    target_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = target_path.with_name(f".{target_path.name}.{uuid.uuid4().hex}.restore")
    recovery = None
    try:
        backup_database(source_path, temporary)
        validate_database(temporary)
        if target_path.exists():
            recovery = target_path.with_name(
                f"{target_path.name}.recovery_{datetime.now():%Y%m%d_%H%M%S_%f}"
            )
            backup_database(target_path, recovery)
        temporary.replace(target_path)
    finally:
        temporary.unlink(missing_ok=True)
    return target_path, recovery


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="SQLite backup to restore")
    parser.add_argument(
        "--confirm",
        action="store_true",
        help="confirm replacing the active database after validation",
    )
    args = parser.parse_args(argv)
    if not args.confirm:
        parser.error("restore requires explicit --confirm")

    base = Path(__file__).resolve().parent.parent
    target = base / "instance" / "expense_tracker.db"
    try:
        restored, recovery = restore_database(args.source, target)
    except (FileNotFoundError, FileExistsError, ValueError, sqlite3.DatabaseError) as error:
        print(f"Restore failed: {error}", file=sys.stderr)
        return 1

    print(f"Restored and verified {restored}")
    if recovery:
        print(f"Previous database preserved at {recovery}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
