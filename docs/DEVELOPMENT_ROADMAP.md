# Personal OS 2027 Development Roadmap

This roadmap evolves the existing Flask application incrementally. Existing finance URLs, behavior, and data remain compatibility requirements. Completion claims require automated evidence and, where indicated, verification in the running application.

## Stage 1 — Audit and protection

- [x] Inspect source, routes, models, templates, services, tests, configuration, dependencies, and scripts.
- [x] Record the existing source baseline, audit findings, and preservation boundary.
- [x] Remove the September/October finance CSVs from public Git history at the user's request; retain ignored local copies for future import.
- [x] Add backup and restore scripts using SQLite's online backup API, validation, explicit restore confirmation, and a recovery backup.
- [x] Add financial safety/regression coverage for transaction validation, filtering, category references, and CSV import behavior.
- [ ] Obtain and verify an online backup of the actual SQLite database.
- [ ] Inspect actual schema, table/record counts, migration state, and financial reconciliation.
- [ ] Reconcile the actual database and CSV files on disposable copies before any real-data cutover.

**Exit gate:** The real source has a verified backup; actual legacy data reconciles; the finance regression suite passes against a copy.

## Stage 2 — Migration and platform foundation

- [x] Add Alembic baseline verification and additive Personal OS migrations; test fresh, matching-legacy, and partial-schema cases on disposable databases.
- [x] Restrict `db.create_all()` to configurations that explicitly opt in (currently tests); ordinary application startup expects migrations.
- [x] Add production secret validation, database health check, API error responses, and startup migration/category-seeding checks.
- [x] Document architecture, schema, security, API, AI, backup/restore, testing, and user workflows.
- [ ] Verify the migration baseline against the actual legacy database; generate a tailored migration if it differs.
- [ ] Resolve SQLite overall-budget uniqueness and finish broader logging, upload/API limits, authentication boundary, and security review.
- [ ] Complete unified responsive navigation, accessibility, and global search.

## Stage 3 — Personal OS core

- [x] Data-backed overview dashboard for current finance, goals, projects, tasks, journal, and ideas records.
- [x] Journal entries with date-based capture and history.
- [x] Tasks with due dates, dependencies, cycle validation, completion gates, and change history.
- [x] Goals with annual-goal protection and change history.
- [x] Projects with milestones and progress history.
- [x] Idea capture and explicit acceptance/conversion to a task or project.
- [ ] Complete dashboard widget configuration/date filters, journal search/calendar/summaries, recurring tasks, goal reviews/change inbox, project Kanban/timeline, and idea similarity review.

## Stage 4 — Academic management

- [x] Academic year/institution/degree/branch, semester, subject, unit, chapter, and topic hierarchy.
- [x] Study sessions, topic status/confidence/difficulty, syllabus progress, assessments/results, and upcoming exam view.
- [ ] Study-hour trends, grade/performance analytics, topic progress history, and academic review reports.

## Stage 5 — AI assistant

- [ ] Provider abstraction, scoped context retrieval, and validated structured tools.
- [ ] Draft/confirmation flow with action-risk levels and audit records.
- [ ] Hindi, English, and Hinglish support while keeping core workflows usable offline.
- [ ] Request/token controls and tests for untrusted inputs, invalid tools, and data minimization.

## Stage 6 — Calendar, reporting, and knowledge

- [ ] Persistent reminders and daily/weekly/monthly/agenda views.
- [ ] Daily, weekly, monthly, and yearly cross-module reports from stored records only.
- [ ] Searchable knowledge base with links to subjects, projects, goals, tasks, and journal entries.
- [ ] Financial reports for month, quarter, calendar year, Indian financial year, and custom ranges.

## Stage 7 — Backup, polish, and acceptance

- [x] Test backup and restore safeguards against temporary databases.
- [ ] Add scheduled backups, retention, and in-app restore preview/confirmation.
- [ ] Complete mobile, accessibility, performance, and user-acceptance review across modules.
- [ ] Run full regression, migration, and security validation after feature completion.
- [ ] Complete final documentation and finance reconciliation on the accepted migrated database.

## Current constraints

- The actual `instance/expense_tracker.db` is absent from this checkout. Do not claim its schema inspection, migration, or reconciliation is complete.
- Migration tests use disposable databases, including a model-matching fixture; they do not contain the user's historical data.
- AI credentials are optional and must be configured outside Git. Never request them in chat or commit them.
