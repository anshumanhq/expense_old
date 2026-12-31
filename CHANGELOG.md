# Changelog

## Unreleased

- Added an Alembic baseline that creates the legacy schema on a fresh database, verifies existing finance schema before recording a revision, and rejects partial/mismatched schemas.
- Added additive Goal, Project, Task, Journal, and Idea data models and workflows with history, confirmations, dependencies, and explicit idea conversion.
- Added academic year/semester/subject structure, unit/chapter/topic syllabus tracking, study sessions, assessment results, progress metrics, and an upcoming exam view.
- Combined real finance totals with tasks, goals, projects, journal, and active academic data on the dashboard.
- Restricted schema auto-creation to explicit test configuration; production and ordinary startup use migrations.
- Improved transfer form handling, transaction validation, category retention, filters/pagination, atomic CSV import/export fields, and API health/errors.
- Replaced file-copy backup/restore with SQLite online backups, validation, explicit restore confirmation, and recovery backup.
- Removed the September/October finance CSVs from public Git history at the user's direction; local ignored copies were retained.
