# Database Schema

This document describes checked-in ORM/migration definitions, not a verified dump of the user's local database. The local `instance/expense_tracker.db` was unavailable; its live schema and row counts are unknown.

## Legacy finance tables

| Table | Purpose and important columns |
| --- | --- |
| `transactions` | Integer ID; date; `amount_paise` integer; debit/credit/transfer type; description; category/subcategory/account/payment method/notes; AI category fields; recurring/essential flags; transfer group/destination; timestamps and soft-delete timestamp. |
| `categories` | Integer ID; unique name; expense/income/transfer type; visual metadata; comma-separated subcategories; default flag. |
| `budgets` | Integer ID; nullable category (null means overall); year/month; paise amount; timestamp; unique category/year/month constraint. SQLite nullable uniqueness does not enforce a single overall budget for a month; a dedicated migration remains pending. |
| `app_settings` | Key/value configuration records. |

## Personal OS tables

- `goals` and `goal_changes`: parent-child timeframe hierarchy, status/progress/target/success criteria, lock state, and serialized old/new snapshots.
- `projects`, `project_milestones`, and `project_changes`: goal link, lifecycle, deadline, milestone completion, calculated progress, and history.
- `tasks`, `task_dependencies`, and `task_changes`: optional goal/project links, lifecycle/deadline/estimate, dependency graph, and snapshots.
- `journal_entries`: date, title, body, mood, and timestamps; multiple entries per date are allowed.
- `ideas`: capture/review fields, optional goal link, and nullable links to a converted task or project.
- Academic records: `academic_years`, `semesters`, `subjects`, `syllabus_units`, `syllabus_chapters`, `syllabus_topics`, `study_sessions`, and `academic_exams`. The syllabus is weighted equally per topic; study durations are calculated from entered local start/end times; exam marks are stored as decimals.

Money in Personal OS finance remains integer paise. Calendar/reminder and knowledge-base tables have not been added.

## Migrations

The baseline migration verifies the complete set of expected legacy tables and compares column/type/nullability/constraint/index metadata before recording a revision. If none exist, it creates the legacy schema for a fresh database. A partial schema or any detected difference is an error, not an invitation to overwrite or stamp.

Personal OS and academic migrations are additive. Their downgrades intentionally refuse to drop user-authored data. Actual migration of the private historical database is pending a verified backup and inspection.
