# Existing Application Baseline

Audit date: 2026-12-31
Repository revision: `388ceae` (`main`)

## Audit scope and evidence

The GitHub repository was cloned and its tracked application source, templates, scripts, tests, configuration, requirements, and startup scripts were inspected. The user's Windows folder listing was also supplied. No local Windows files are mounted in this session.

The database path reported by the user is `instance/expense_tracker.db`; the file is excluded from Git and is not present in the cloned repository. The actual SQLite schema, row counts, constraints, migration version, and financial totals therefore remain **unverified**. The empty/untracked `migrations` directory in the supplied tree is not a usable migration history. No data migration or database mutation has been run.

The initial revision tracked `import-data/september_2026.csv` and `import-data/october_2026.csv`. After confirming the repository was public, the user requested their removal from public Git history. The rewritten `main` no longer contains either file; local working copies remain ignored for future migration. Their contents are not duplicated in this audit.

## Architecture

- Flask application factory in `app/__init__.py`.
- SQLAlchemy, Flask-Migrate, and Flask-WTF CSRF extensions.
- SQLite configured at `instance/expense_tracker.db`.
- Models: `Transaction`, `Category`, `Budget`, and `AppSetting`.
- Blueprints: dashboard, transactions, analytics, categories, budgets, exports/import, settings, and JSON API.
- Services: accounting, analytics, categorization/AI insights, filtering, CSV import, and CSV/Excel export.
- Server-rendered Jinja templates with a small CSS/JavaScript frontend and Chart.js loaded from a CDN.
- Windows batch scripts create the virtual environment and run `flask db upgrade` before starting the app.
- Dependencies are pinned in `requirements.txt`; pytest tests cover selected financial services and CSRF/API error behavior.

## Existing data model

The source model definitions describe:

- `transactions`: integer primary key, date, positive/negative-capable `BigInteger` `amount_paise`, debit/credit/transfer type, description, optional category/subcategory/account/payment method/notes, AI categorization fields, recurring/essential flags, transfer group/destination, timestamps, and `deleted_at`.
- `categories`: integer primary key, unique name, type, color/icon, comma-separated subcategories, default flag, and timestamp.
- `budgets`: integer primary key, nullable category foreign key (null denotes overall budget), year/month, paise amount, and timestamp. The declared unique constraint is `(category_id, year, month)`.
- `app_settings`: string key and text value.

These are source-code declarations only; their equivalence to the user's existing database must be checked before migration.

## Existing routes and behavior

| Area | Routes / current behavior |
| --- | --- |
| Dashboard | `/` shows current-month totals, category and daily charts, counts, average, and largest expense from database queries. |
| Transactions | `/transactions/` lists filtered active rows with 25-row pagination; `/new`, `/<id>/edit`, and `/<id>/delete` support add/edit/soft-delete. |
| Analytics | `/analytics/` displays date/type/category/amount/keyword-filtered reports; `/analytics/ask` sends computed financial aggregates to the AI provider. |
| Categories | `/categories/` creates and lists categories; non-default categories can be deleted. No edit/merge flow is present. |
| Budgets | `/budgets/` creates/updates monthly category or overall budgets and displays spending utilization. |
| Import/export | `/io/` supports CSV preview/confirm, CSV and Excel transactions exports, and CSV summaries. |
| Settings | `/settings/` displays AI configuration and tests the OpenRouter connection. |
| API | `/api/categorize` provides AI category suggestions; `/api/totals` returns filtered financial totals. |

Financial totals are computed in paise, and transfers are separated from debit/credit totals. Transactions are soft-deleted. Category and budget behavior, filtering, export and import implementations were inspected in source; their operation against the user's real data has not been verified.

## Existing tests

The repository includes tests for accounting totals and deleted records, date/amount filters, category breakdowns, averages, CSV parsing and formula-injection escaping, AI-provider failure cases, CSRF, 404 handling, and invalid API filters. It does not currently include migration/reconciliation, transaction route CRUD, backup/restore, category deletion history, budget uniqueness, or import atomicity tests.

Test execution is pending: this environment currently has Python 3.12.3 but does not have pytest installed. No test result is claimed.

## Audit findings to resolve

1. `create_app()` calls `db.create_all()` at startup and seeds categories; this bypasses migration-only schema evolution and mutates the database on application startup.
2. No migration scripts are present in the cloned repository, despite `Flask-Migrate` being configured and startup scripts invoking `flask db upgrade`.
3. `SECRET_KEY` falls back to the known development value `dev-insecure-key-change-me`.
4. SQLite uniqueness permits multiple rows where `category_id` is `NULL`; the declared budget uniqueness does not reliably enforce one overall budget per month.
5. CSV import inserts and commits the batch without an explicit rollback/error handling boundary, and a preview error does not prevent valid rows from being imported.
6. Transaction list pagination parses `page` with `int()` without validating malformed or out-of-range input.
7. Custom date parsing accepts equal start/end dates but its error text says the end must be after the start. Supported periods and malformed period combinations need explicit validation.
8. The transaction form does not provide a `transfer_to_account` field, although the model and save handler support it.
9. Deleting a non-default category uses a hard delete without checking transactions that reference it; historical category attribution may be lost or deletion may fail due to the foreign key.
10. Category selection is converted to an integer in the route but not validated to exist or match transaction type.
11. `/api/categorize` can return a non-JSON `None` result when AI is disabled, and AI response handling includes broad exception behavior. API routes need consistent JSON error contracts.
12. Monetary serialization includes a floating-point `amount` in `Transaction.to_dict()`; paise remains the canonical model value, but exports/charts also convert amounts to floats for display.
13. Backup and restore scripts use `shutil.copy2` rather than SQLite's online backup API. Restore overwrites the destination after making a file copy, without validating the backup or asking for explicit confirmation.
14. CSV import confirmation requires the user to select and upload the file again; preview state is not tied to a server-side import draft.
15. The app is explicitly local-only with no authentication. Binding to `127.0.0.1` is a documented assumption; no production deployment/security boundary is configured.
16. No explicit upload size limit, API rate limit, AI request budget, health endpoint, or structured operational logging was found in inspected source.
17. The frontend has a mobile breakpoint and light/dark CSS variables but no mobile hamburger navigation or broader accessibility/keyboard treatment. Chart.js is CDN-hosted.
18. Model database constraints are limited; indexes exist for selected transaction fields, but actual schema indexes and migration state are unknown until the SQLite file is supplied.

## Preservation boundary

No original database file was available to this session, and no code in this audit changed database behavior. Before any migration or first production startup of a changed application, obtain the actual SQLite file through an approved secure channel, make and verify a SQLite online backup, inspect/reconcile its schema and records, then work on a copy. Never commit the database or `.env` file.
