# Feature Acceptance Matrix

Status definitions:

- **Not started** — no implementation.
- **In progress** — implementation underway or materially incomplete.
- **Implemented** — working implementation exists, but acceptance tests are not yet evidenced.
- **Tested** — relevant automated tests pass.
- **Verified** — tested in the running application against the acceptance behavior.
- **Blocked** — required input or external dependency is unavailable; explain below.

An existing source feature is not automatically “Tested” or “Verified.” The current codebase was inspected, but tests could not yet run because pytest is not installed in this environment.

| Feature | Existing implementation | Required changes / acceptance criteria | Dependencies | Tests / evidence | Status |
| --- | --- | --- | --- | --- | --- |
| Existing transaction CRUD | Flask routes add, edit, soft-delete and list transaction records. | Preserve IDs/history; validate fields and category relationships; maintain backward-compatible URLs; include transfer destination in form. | Baseline database, reusable transaction service, migrations. | CRUD route tests, exact paise and soft-delete regression tests. | Implemented |
| Transaction search/filter/pagination | Date/type/category/amount/account/payment/keyword/flags filters and 25-row pagination. | Validate page input; validate custom dates and period combinations; retain filters through pages. | Filter service. | Filter boundary, malformed page/date and route tests. | Implemented |
| Financial dashboard/analytics | Database-backed current-month dashboard; accounting aggregation, category and daily charts; filtered analytics. | Add period configurability, comparisons, monthly/quarterly/calendar/FY reports; transfers excluded from income/expense; no float arithmetic in calculations. | Accounting services and dates. | Exact paise totals, transfer exclusion, date-range tests. | Implemented |
| Budgets | Monthly overall/category budgets and utilization. | Enforce one overall budget per month on SQLite; validate year/month; history, alerting, navigation and reconciliation. | Migration and budget constraints. | Duplicate NULL-category and utilization tests. | Implemented |
| Categories | Create/list; default-category seed; non-default hard delete. | Safe edit/merge and subcategory support; prevent historical attribution loss; validate types/colors/relations. | Transaction references and migration. | Category delete/merge/referential integrity tests. | Implemented |
| CSV import/export | CSV preview/confirm, duplicate check; CSV, summary CSV and Excel export. | Atomic imports, signed/row-level outcomes, exact duplicate policy, safe preview persistence, JSON backup/restore and reports. | Legacy database and import format mapping. | Atomic rollback, duplicates, CSV/Excel and CSV reconciliation tests. | Implemented |
| AI categorization/insights | Optional OpenRouter category suggestion and aggregate-based financial question endpoint. | Provider abstraction; reliable JSON errors; request/token limits; safe tool schema and confirmations; Hindi/English/Hinglish; no arbitrary SQL. | Optional external provider key; AI tool layer. | Provider failures, validation, action confirmation, rate-limit tests. | Implemented |
| CSRF/security baseline | Flask-WTF CSRF is enabled; some inputs and file exports are handled safely. | Require production secret; local access boundary; upload limits, rate limits, logging, security headers and audit trail; review XSS/API errors. | Configuration and deployment decisions. | Existing security tests plus targeted security tests. | Implemented |
| Backup / restore | Timestamped scripts copy the DB file and restore from a supplied file with a simple recovery copy. | SQLite online backup, integrity checks, restore preview/confirmation, safe recovery backup, retention and tests. | Actual database copy for verification. | Backup-open/integrity/restore recovery tests. | Implemented |
| Migration baseline / schema evolution | Flask-Migrate extension is initialized; startup batch calls `flask db upgrade`; no migration scripts checked in. | Inspect real schema, verified backup, compatible baseline, forward migrations; remove production startup `create_all()`. | Original SQLite database. | Migration-on-copy and before/after reconciliation. | Blocked — original DB unavailable |
| Legacy DB / CSV reconciliation | Model/source format supports core transaction fields; monthly CSV files are present. | Import existing DB and CSVs without duplicates; reconcile counts, paise totals, categories, budgets, transfers and deleted records. | Original DB and any backup files. | Verified migration report on copies. | Blocked — original DB unavailable |
| Personal OS dashboard | No Personal OS views or records. | Real-data widgets for daily tasks, study, goals, projects, finance and AI insights; configuration and date filters. | Journal, tasks, academics, goals, projects, finance. | Dashboard service and route tests; UI verification. | Not started |
| Journal / activity tracking | No journal or activity models/routes. | Quick entries, multiple daily events, Markdown, search/calendar and summaries; never fabricate missed days. | Migrations, audit/history. | Entry/search/date and empty-day tests. | Not started |
| Academic management | No academic models/routes. | Institution/year/semester/subject/syllabus hierarchy, statuses, study sessions, exams and metrics with documented topic weighting. | Migrations, academic services. | Syllabus math, sessions, exams, progress tests. | Not started |
| Goal engine / lock / history | No goal model or workflows. | Goal hierarchy; lock active annual goals against silent AI changes; change inbox, conflict review, explicit approval and history. | Migrations, tasks, audit log, AI confirmations. | Lock invariants, history and confirmation tests. | Not started |
| Projects / milestones | No project models/routes. | Lifecycle, milestones, linked goals/tasks, history, realistic progress, timeline/Kanban and archive. | Goals, tasks, audit history. | Relationship, status, milestone and progress tests. | Not started |
| Universal task management | No task models/routes. | Statuses/views, dependencies, subtasks, recurrence, history, deadlines and links to goals/projects/subjects. | Goals/projects/academics, migrations. | Dependencies, cycles, completion and recurring-task tests. | Not started |
| Idea inbox | No idea/backlog model or workflow. | Capture, review, similarity hints and explicit conversion to tasks/projects/goal proposals; no automatic commitments. | Goals, projects, tasks, AI. | Capture/status/conversion confirmation tests. | Not started |
| AI personal assistant/tools | Only finance-specific categorization and aggregate question answering exist. | Validated structured tools, scoped context, draft/confirm flows, memory separation and provider abstraction. | AI provider, all domain services, audit records. | Tool schema, authorization/confirmation and data scope tests. | Not started |
| Calendar / reminders | No calendar, scheduler, or reminder records. | Persistent schedule, daily/weekly/monthly/agenda views, recurring reminders, notification preferences/history. | Tasks, exams, milestones, scheduler. | Restart persistence, recurrence, due-time tests. | Not started |
| Cross-module reports | Financial analytics and CSV/Excel exports only. | Actual-data daily/weekly/monthly/yearly reports and CSV/JSON/Excel/PDF export where appropriate; distinguish actuals from estimates. | All modules, export services. | Report aggregate/date-boundary/export tests. | Not started |
| Knowledge base / global search | No knowledge or global search implementation. | Searchable notes/resources/tags linked to subjects, projects, goals, tasks and journal. | Migrations and search service. | Search/filter/link tests. | Not started |
| Unified responsive UX | Jinja interface, sidebar, CSS mobile breakpoint, theme toggle and Chart.js charts. | Personal OS navigation, hamburger/mobile UX, quick entry, accessible states, real widgets, no overflow; retain finance routes. | Product modules and design system. | Template/route checks and manual mobile verification. | In progress |
| Documentation and release acceptance | README and source docs exist; audit/migration/roadmap/status/matrix were added in this pass. | Add actual architecture, schema, AI/API/security/user/backup/testing docs and changelog; keep documentation synchronized with implemented behavior. | Feature implementation decisions. | Documentation checks and final acceptance checklist. | In progress |

## Status notes

- The matrix records source inspection, not an end-to-end execution claim.
- “Blocked” is limited to migration/reconciliation tasks requiring the real excluded SQLite database.
- Test execution is currently pending dependency setup; do not upgrade finance rows to “Tested” based solely on test files existing.
