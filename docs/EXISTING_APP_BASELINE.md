# Existing Application Baseline

Audit date: 2026-12-31
Repository revision: `388ceae` (`main`)

## Audit scope and evidence

This document first captures the source-based state at the audit-start revision, then records implementation changes in the addendum below. The audit-start descriptions are not a claim that the current checkout remains unchanged.

The GitHub repository was cloned and its tracked application source, templates, scripts, tests, configuration, requirements, and startup scripts were inspected. The user's Windows folder listing was also supplied. No local Windows files are mounted in this session.

The database path reported by the user is `instance/expense_tracker.db`; the file is excluded from Git and is not present in the cloned repository. The actual SQLite schema, row counts, constraints, migration version, and financial totals therefore remain **unverified**. No data migration or database mutation has been run against the actual database.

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

The original repository included tests for accounting totals and deleted records, date/amount filters, category breakdowns, averages, CSV parsing and formula-injection escaping, AI-provider failure cases, CSRF, 404 handling, and invalid API filters. The current checkout also has transaction validation, migration, backup/restore, import/export safety, and Personal OS core tests.

The latest full suite reported `54 passed`. These tests use disposable databases and do not establish compatibility with the absent user database.

## Audit findings to resolve

1. At audit start, `create_app()` called `db.create_all()` and seeded categories on every startup. The current application only does this when `AUTO_CREATE_SCHEMA` is explicitly enabled (the test configuration); regular startup uses migrations. `start.bat` applies migrations and invokes an explicit, idempotent default-category seed command.
2. The audit-start checkout had no usable migration scripts. The current checkout includes `bad4acd25a54` (legacy finance schema baseline verification or fresh schema bootstrap) and `1acde8a4e631` (additive Personal OS tables). On a database with the four expected finance tables, the baseline compares its schema to fixed legacy metadata and stops without stamping if differences are detected. Real-database verification remains outstanding.
3. `SECRET_KEY` originally fell back to the known development value `dev-insecure-key-change-me`. Production startup now rejects missing/short/default keys and requires an explicitly configured key.
4. SQLite uniqueness permits multiple rows where `category_id` is `NULL`; the declared budget uniqueness does not reliably enforce one overall budget per month.
5. CSV import initially lacked an explicit rollback boundary and allowed importing valid rows when other rows were invalid. Import is now rolled back on database errors and confirmation is blocked when preview errors exist.
6. Transaction list pagination now rejects malformed and non-positive page values with HTTP 400.
7. Custom date ranges now require both dates; invalid period names and months are rejected. Equal start/end dates remain a supported one-day inclusive range.
8. The transaction form now captures transfer destination, and transaction-form validation lives in a reusable service.
9. Category deletion now refuses to delete categories referenced by transactions, AI suggestions, or budgets, preserving historical links.
10. Transaction form category IDs are now checked for existence and compatible transaction type.
11. `/api/categorize` has a JSON fallback for missing suggestions; API 404/500 responses are JSON, and the `/health` endpoint checks database connectivity. AI provider exception handling and request limits still need review.
12. Monetary serialization includes a floating-point `amount` in `Transaction.to_dict()`; paise remains the canonical model value, but exports/charts also convert amounts to floats for display.
13. Backup and restore scripts initially used `shutil.copy2`. They now use SQLite's online backup API, integrity/schema checks, a recovery backup, and an explicit `--confirm` restore flag. Automatic scheduling and UI preview/confirmation remain unimplemented.
14. CSV import confirmation requires the user to select and upload the file again; preview state is not tied to a server-side import draft.
15. The app is explicitly local-only with no authentication. Binding to `127.0.0.1` is a documented assumption; no production deployment/security boundary is configured.
16. A database health endpoint and error logging have been added. Upload size limits, API rate limits, AI request budgets, and structured operational logging remain unimplemented.
17. The frontend has a mobile breakpoint and light/dark CSS variables but no mobile hamburger navigation or broader accessibility/keyboard treatment. AI suggestions are now rendered as text rather than untrusted HTML. Chart.js is CDN-hosted.
18. Model database constraints are limited; indexes exist for selected transaction fields. SQLite nullable-category uniqueness still does not enforce one overall budget per month. The actual schema/indexes and migration state remain unknown until the SQLite file is supplied.

## Current implementation addendum (2026-12-31)

- Added goal, goal-change, project, project-milestone, project-change, task, task-dependency, task-change, journal-entry, and idea models with corresponding Alembic tables.
- Added academic years, semesters, subjects, syllabus units/chapters/topics, study sessions, and exams/results through an additive Alembic revision.
- Added `/goals`, `/projects`, `/tasks`, `/journal`, and `/ideas` workflows. Active annual goal protected-field changes require explicit confirmation and a reason; task dependencies are checked for cycles and block premature completion; project progress/history is derived through service logic; idea conversion is explicit.
- The home dashboard now composes real finance, goals, projects, tasks, journal, and ideas data. It does not yet provide academic or AI widgets, configurable cards, or date-range filters.
- The dashboard also displays active-year syllabus completion, recorded study time, and upcoming assessments. Topic progress is equally weighted and the UI states that rule.
- SQLite migrations were tested against fresh, matching legacy-fixture, and partial-schema databases. The legacy-fixture test preserved a sample transaction ID, amount in paise, and description. This is not validation of the private historical database.
- The initial finance CSV files were removed from public Git history after explicit user authorization; ignored local copies remain in the local working tree for possible future migration.

## Preservation boundary

No original database file was available to this session. Before migrating the actual database, obtain it through an approved secure channel, make and verify a SQLite online backup, inspect/reconcile its schema and records, then work on a copy. The migration baseline deliberately aborts on a partial or mismatched finance schema; do not bypass that guard or run a hand-written stamp. Never commit the database or `.env` file.
