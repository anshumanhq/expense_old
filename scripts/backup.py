"""Create and verify a consistent SQLite backup."""
import sqlite3
import sys
from contextlib import closing
from datetime import datetime
from pathlib import Path


def backup_database(source_path, target_path):
    source_path = Path(source_path)
    target_path = Path(target_path)
    if not source_path.is_file():
        raise FileNotFoundError(f"Database not found: {source_path}")
    if source_path.resolve() == target_path.resolve():
        raise ValueError("Backup destination must differ from the source database.")
    if target_path.exists():
        raise FileExistsError(f"Backup already exists: {target_path}")

    target_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with closing(sqlite3.connect(str(source_path))) as source:
            with closing(sqlite3.connect(str(target_path))) as destination:
                source.backup(destination)
                destination.commit()
                result = destination.execute("PRAGMA integrity_check").fetchone()
                if not result or result[0] != "ok":
                    raise sqlite3.DatabaseError("Backup integrity check failed.")
    except Exception:
        target_path.unlink(missing_ok=True)
        raise
    return target_path


def main():
    base = Path(__file__).resolve().parent.parent
    source = base / "instance" / "expense_tracker.db"
    if not source.exists():
        print("No database to back up yet.")
        return 0
    target = base / "backups" / f"expense_tracker_{datetime.now():%Y%m%d_%H%M%S_%f}.db"
    backup_database(source, target)
    print(f"Verified backup written to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
