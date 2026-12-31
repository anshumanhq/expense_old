"""Create a timestamped backup of the SQLite database."""
import shutil, sys
from datetime import datetime
from pathlib import Path

def main():
    base = Path(__file__).resolve().parent.parent
    db_file = base / "instance" / "expense_tracker.db"
    if not db_file.exists():
        print("No database to back up yet."); return
    dest = base / "backups"
    dest.mkdir(exist_ok=True)
    target = dest / f"expense_tracker_{datetime.now():%Y%m%d_%H%M%S}.db"
    shutil.copy2(db_file, target)
    print(f"Backup written to {target}")

if __name__ == "__main__":
    main()