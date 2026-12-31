# Personal OS 2027 Development Roadmap

This roadmap begins with protection and evidence-based migration, then evolves the existing Flask application incrementally. Existing finance URLs, behavior, and data remain compatibility requirements. Completion claims must be backed by automated tests and, where indicated, application verification.

## Stage 1 — Audit and protection

- [x] Inspect the tracked source, routes, models, templates, services, tests, configuration, and scripts.
- [x] Record the existing source-based baseline and audit findings.
- [x] Identify the legacy database path and note that it is not available in the Git checkout.
- [ ] Obtain and verify a SQLite online backup of the actual database.
- [ ] Inspect actual SQLite schema, migration state, record counts, and financial reconciliation.
- [ ] Expand financial regression tests for routes, transfers, categories, budgets, imports, exports, and soft deletion.
- [ ] Replace unsafe startup schema creation with reviewed migrations.
- [ ] Resolve critical security, import atomicity, category-history, and backup/restore issues.

**Exit gate:** A verified backup exists; legacy database reconciliation is captured; the existing finance regression suite passes on a database copy.

## Stage 2 — Core platform foundation

- [ ] Establish safe Alembic migrations and schema documentation.
- [ ] Add configuration validation, secret handling, logging, consistent errors, health checks, and secure local access defaults.
- [ ] Add audit/history foundations and global search.
- [ ] Build unified navigation and responsive design system while preserving existing finance URLs.

## Stage 3 — Personal OS core

- [ ] Dashboard widgets and date-range configuration backed by real records.
- [ ] Journal and activity log.
- [ ] Universal tasks, dependencies, recurrence, history, and views.
- [ ] Goals, milestones, goal lock/change inbox, history, and weekly review.
- [ ] Projects, milestones, linked tasks/goals, and progress history.
- [ ] Ideas inbox and reviewed conversion workflows.

## Stage 4 — Academic management

- [ ] Academic hierarchy, subjects, units, chapters, and topics.
- [ ] Study sessions and topic status/confidence/revision history.
- [ ] Exams/results and academic analytics with explicit progress calculations.

## Stage 5 — AI assistant

- [ ] Provider abstraction, context retrieval, and structured validated tools.
- [ ] Draft/confirmation workflow with audit events and action-risk levels.
- [ ] Hindi, English, and Hinglish request handling, while keeping all core workflows usable without AI.
- [ ] Token/request controls and tests for untrusted inputs and invalid tool arguments.

## Stage 6 — Calendar, reporting, and knowledge

- [ ] Persistent reminders and calendar views.
- [ ] Daily/weekly/monthly/yearly reports based only on stored records.
- [ ] Searchable knowledge base and cross-module links.
- [ ] Financial reports for month, quarter, calendar year, Indian financial year, and custom ranges.

## Stage 7 — Backup, polish, and acceptance

- [ ] SQLite online backup, integrity validation, safe restore preview/confirmation, retention, and tests.
- [ ] Mobile/accessibility/performance review and user acceptance across modules.
- [ ] Full regression, migration, security, and module test suites.
- [ ] User/developer/security/API documentation updated to actual behavior.
- [ ] Final finance reconciliation on the accepted migrated database.

## Current execution constraints

- The actual local SQLite database is absent from the cloned repository. Do not claim its migration or reconciliation is complete.
- Python 3.12.3 is available in this environment, but pytest is not currently installed; test execution is pending environment setup.
- No migration files are checked into the repository, so there is no known Alembic revision to apply.
- AI credentials are optional and must be configured outside Git; do not request them in chat or commit them.
