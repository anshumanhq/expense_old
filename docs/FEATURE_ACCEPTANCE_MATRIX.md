# Feature Acceptance Matrix

Status definitions:

- **Not started** — no implementation.
- **In progress** — implementation exists but is materially incomplete.
- **Implemented** — working implementation exists, but acceptance tests are not evidenced.
- **Tested** — relevant automated tests pass.
- **Verified** — checked in the running application against the acceptance behavior.
- **Blocked** — required input or external dependency is unavailable; explain below.

| Feature | Current implementation | Remaining acceptance criteria | Tests / evidence | Status |
| --- | --- | --- | --- | --- |
| Transaction CRUD | Add/edit/soft-delete/list; reusable form validation; transfer destination supported. | Preserve actual legacy rows; complete route-level regression and running-app checks. | Transaction safety tests are included in the 50-test full-suite result. | Tested |
| Transaction search/filter/pagination | Date/type/category/amount/account/payment/keyword/flags filters and pagination; malformed pages, date periods, and booleans are rejected. | Verify all combinations and boundaries against actual legacy data. | Filter boundary and invalid-input tests pass. | Tested |
| Financial dashboard/analytics | Existing paise-based totals, category/daily breakdowns, income/expense reporting; transfers are excluded from totals. | Configurable periods, monthly/quarterly/calendar/FY reports, comparisons, and full UI verification. | Existing accounting/analytics tests pass; broader reports remain. | In progress |
| Budgets | Monthly overall/category budgets and utilization remain. | Enforce one overall budget per month under SQLite NULL semantics; validate historical budgets and add alerts/navigation. | Existing budget behavior retained; nullable uniqueness and real-data reconciliation remain unverified. | In progress |
| Categories | Create/list/default seed; deletion is blocked where transactions, AI suggestions, or budgets reference a category. | Safe edit/merge/subcategory workflow, complete constraints, and legacy-data verification. | Category-preservation checks run in the finance suite. | In progress |
| CSV import/export | CSV preview/confirm, duplicate checks, atomic confirmation, field preservation, CSV/Excel exports. | Persistent preview drafts, full import history/reconciliation, legacy CSV deduplication, and UI verification. | Parsing, invalid-row blocking, rollback, mapping, and export tests pass. | Tested |
| AI finance categorization/insights | Existing optional OpenRouter functionality remains; suggestion output is rendered safely. | Provider abstraction, request/rate/token limits, Hindi/English/Hinglish, and stronger context/error tests. | Existing provider and safe-render tests pass; broader controls remain. | In progress |
| CSRF/security baseline | CSRF enabled; production requires a unique secret of at least 32 characters; health endpoint and JSON API errors exist. | Authentication/access boundary, upload limits, rate limiting, security headers, audit logging, and broader review. | Production-secret, health, API-error, CSRF, and input-validation tests pass. | In progress |
| Backup / restore | SQLite online backup, integrity/schema validation, explicit restore confirmation, recovery backup, atomic replacement. | Scheduled backups, retention, UI preview/confirmation, and real-database recovery test. | Temporary-database backup/restore tests pass. | In progress |
| Alembic migrations | `bad4acd25a54` verifies/bootstraps legacy finance tables; `1acde8a4e631` adds Personal OS core; `7d3b91a2c60f` adds academics. Normal startup does not create tables. | Verify actual schema; write tailored migration for any mismatch; reconcile before cutover. | Fresh, matching-legacy fixture, partial-schema rejection, and academic migration tests pass; actual database is unavailable. | Blocked — actual database unavailable |
| Legacy DB / CSV reconciliation | Migration plan and report template document exact preservation/reconciliation gates. | Securely obtain DB, take verified online backup, inspect rows/totals, deduplicate CSVs, and reconcile on copies. | No real input data has been inspected or migrated. | Blocked — actual database unavailable |
| Personal OS dashboard | Data-backed finance, goals, projects, tasks, journal, ideas, and active-year academic summaries/upcoming assessments. | AI insights, date filters, configurable cards, mobile verification. | Dashboard routes render against test data; no manual UI verification. | In progress |
| Journal / activity tracking | Date-based journal entries with create/list workflows. | Multiple activity events, Markdown safety, search/calendar, daily/weekly summaries. | Journal creation and retrieval tests pass. | In progress |
| Academic management | Institution/year/semester/subject/unit/chapter/topic hierarchy; study sessions with exact entered duration; topic status/confidence/difficulty; exams/results; 30-day assessment calendar. Syllabus completion weights topics equally. | Study-hour trends, grade/weak-subject analytics, progress history, edit/delete workflows, manual UI acceptance. | Academic CRUD workflows, equal-weight progress, session validation, marks validation, and page rendering tested; UI not manually verified. | In progress |
| Goals / annual lock / history | Goals and changes; active annual protected fields require explicit confirmation and a reason. | Goal hierarchy, change inbox/conflict analysis, quarterly/monthly review, richer progress criteria. | Goal-lock invariants and history tests pass. | In progress |
| Projects / milestones | Projects, milestones, linked goal, progress/change history, detail view. | Task linking, timeline/Kanban, resources/notes, archive, richer progress rules. | Project milestone/progress tests pass. | In progress |
| Universal task management | Tasks, status/due dates, goals/projects, dependencies, cycle validation, completion gates, history. | Academic links, recurring tasks, workload scoring, bulk operations, complete task views. | Dependency, cycle, completion, and history tests pass. | In progress |
| Idea inbox | Capture/review states and explicit conversion into a task or project. | Similarity detection, richer review fields, goal proposal/research conversions. | Explicit conversion and status tests pass. | In progress |
| AI personal assistant/tools | Not implemented beyond finance-specific AI features. | Scoped context, validated tool schemas, draft/confirm flows, action risk levels, structured memory, multilingual support. | No cross-module assistant/tool tests. | Not started |
| Calendar / reminders | Not implemented. | Persistent scheduler, tasks/exams/milestones/events, recurrence, notifications, preferences/history. | No calendar or scheduler tests. | Not started |
| Cross-module reports | Financial analytics and CSV/Excel exports exist. | Actual-data daily/weekly/monthly/yearly reports and CSV/JSON/Excel/PDF exports. | No cross-module report implementation/tests. | Not started |
| Knowledge base / global search | Not implemented. | Searchable notes/resources/tags linked to subjects, projects, goals, tasks, journal. | No knowledge/search models or tests. | Not started |
| Unified responsive UX | Existing Jinja finance UI is retained; navigation now includes core Personal OS pages and dashboard. | Mobile hamburger, accessibility/keyboard support, empty/error/loading states, responsive checks, preserve all finance routes. | No manual mobile or accessibility verification. | In progress |
| Documentation and release acceptance | Baseline, migration, roadmap, matrix, architecture, schema, AI, API, security, backup, testing, user guide, README, and changelog exist. | Keep docs synchronized; complete acceptance and real-data migration report after DB access. | Documentation updated to distinguish tested fixtures from unavailable real data. | In progress |

## Status notes

- Latest full suite, including academic module and migration tests: `54 passed`.
- These tests use disposable databases, including a schema-matching legacy fixture. They do not establish compatibility with the user's private database.
- No feature is marked **Verified** because no runtime UI acceptance pass has been performed.
- The real-database migration/reconciliation block must not be bypassed by force-stamping or running migrations against the only copy.
