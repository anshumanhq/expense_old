# AI Personal Expense Tracker

Local Windows app for personal finance: transaction CRUD, advanced filters,
Chart.js analytics, AI-powered categorization & insights via OpenRouter,
CSV import, CSV/Excel export, budgets, backups.

## Install

1. Install Python 3.10+ from python.org (tick "Add to PATH").
2. Open the project folder, double-click `setup.bat`.
3. (Optional) Edit `.env` and set `OPENROUTER_API_KEY`.
4. Double-click `start.bat`.
5. Open http://127.0.0.1:5000 in your browser.

## Configure OpenRouter

- Sign up at openrouter.ai, create an API key.
- Add `OPENROUTER_API_KEY=sk-...` to `.env`.
- Optionally set `OPENROUTER_MODEL` (default: `openai/gpt-4o-mini`).
- Test in Settings page or leave blank — all non-AI features still work.

## Backup / Restore

- Backup: `python scripts/backup.py` → writes `backups/expense_tracker_<ts>.db`.
- Restore: `python scripts/restore.py backups/<file>.db`.

## Demo data (optional)

`python scripts/demo_data.py` — only inserts when DB is empty.

## Run tests
```
venv\Scripts\activate
pytest -q
```

## Known limitations

- Single-user, local-only. No authentication is implemented (bind to 127.0.0.1).
- The SQLite file lives at `instance/expense_tracker.db`. It is **not**
  encrypted; use BitLocker or similar at the OS level.
- AI responses are treated as untrusted. They are validated against
  existing categories but should not be relied on for accounting.
- Migrations: run `flask db upgrade` after pulling updates (setup.bat does
  this automatically on first launch).