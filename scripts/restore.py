"""Restore a backup file into instance/expense_tracker.db."""
import sys, shutil
from pathlib import Path

def main(src):
    base = Path(__file__).resolve().parent.parent
    src = Path(src)
    if not src.exists():
        print(f"Backup not found: {src}"); sys.exit(1)
    target = base / "instance" / "expense_tracker.db"
    if target.exists():
        auto = target.with_suffix(f".bak_{target.stat().st_mtime:.0f}")
        shutil.copy2(target, auto)
        print(f"Existing DB saved as {auto}")
    shutil.copy2(src, target)
    print(f"Restored {src} → {target}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/restore.py backups/your_backup.db"); sys.exit(1)
    main(sys.argv[1])