# Personal OS 2027

Personal OS 2027 is being built by evolving the existing Flask expense tracker without discarding its finance code or data. Existing finance features remain alongside goals with change history and annual-goal locking, tasks and dependencies, projects and milestones, a daily journal, an idea inbox, and academic years/semesters/subjects/syllabus tracking with study sessions and assessments.

Academic analytics are still partial; the cross-module AI assistant, personal calendar/reminders, knowledge base, and complete reporting suite are not implemented yet. See `docs/IMPLEMENTATION_STATUS.md` and `docs/FEATURE_ACCEPTANCE_MATRIX.md` for evidence-based status.

## Install and run on Windows

1. Install Python 3.10+ from python.org.
2. Open the project folder and run `setup.bat`.
3. Optionally set `OPENROUTER_API_KEY` in the local `.env` for existing finance categorization/insights.
4. Run `start.bat`; it applies Alembic migrations, initializes defaults only when the category table is empty, and then launches the app.
5. Open http://127.0.0.1:5000.

Do not commit `.env`, SQLite databases, backups, or the local September/October CSV import files. They are ignored by Git.

## Migration and data safety

The first migration creates the legacy finance schema on a fresh database. When it finds existing legacy tables, it compares the schema to the checked-in baseline and aborts without stamping if the schema is partial or differs. Subsequent revisions add Personal OS core and academic tables without rewriting transaction data.

Before applying migrations to a real finance database, create and verify a SQLite online backup and reconcile the actual schema. The original database was not available in this development session; no real database migration or financial reconciliation has been performed. Read `docs/DATA_MIGRATION_PLAN.md` first.

## Configure AI

- Configure `OPENROUTER_API_KEY` and optionally `OPENROUTER_MODEL` in `.env`.
- The current AI functionality is limited to transaction categorization and finance insights.
- The rest of the application remains usable when AI is unavailable.

## Backup / restore

- Backup: `python scripts/backup.py` creates and integrity-checks a consistent SQLite online backup in `backups/`.
- Restore: stop the application, then run `python scripts/restore.py backups/<file>.db --confirm`. The source is validated and the current database is saved as a recovery backup before replacement.
- Scheduled backups, retention, and an in-app restore preview are not implemented yet. See `docs/BACKUP_RESTORE.md`.

## Tests

```text
python -m pytest -q
```

Migration tests use disposable databases, including a schema-matching legacy fixture; they do not contain or replace the user's historical data.

## Deployment and security

The app is intended for a single local user and should bind to `127.0.0.1`. Production startup requires `APP_ENV=production` and a unique `SECRET_KEY` at least 32 characters long. The SQLite database is not encrypted; use operating-system disk encryption and keep backups private.
