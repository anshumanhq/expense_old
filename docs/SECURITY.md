# Security Notes

## Implemented

- CSRF protection for form submissions.
- Production startup rejects the development secret and requires a configured key of at least 32 characters.
- SQLAlchemy parameterized query usage; no AI arbitrary-SQL execution.
- CSV/Excel formula-injection escaping.
- Database health errors are logged and return a minimal JSON response.
- API 404/500 responses are JSON; user-facing errors do not expose exception details.
- File restore validates a source and preserves a recovery backup before replacement.
- Finance CSV datasets, `.env`, databases, and backups are excluded from Git.

## Limitations

- Single-user local app; no authentication or authorization layer. Bind only to loopback.
- SQLite is not encrypted by the application.
- API/AI rate limits, token budgets, upload size limits, security headers, and structured audit coverage remain incomplete.
- The personal AI assistant is not implemented.
- Review `docs/LEGACY_MIGRATION_REPORT.md` before migrating actual financial records.
