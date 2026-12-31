# Architecture

## Current structure

- Flask application factory with SQLAlchemy, Flask-Migrate, and Flask-WTF.
- SQLite is the default store; `DATABASE_URL` can override the URI.
- Jinja templates and a small responsive CSS/JavaScript frontend.
- Existing finance services remain in place; new domain behavior is separated into service modules.
- AI remains an optional OpenRouter integration used by finance categorization and insights only.

## Current domains

| Domain | Models / services | Routes |
| --- | --- | --- |
| Finance | Transaction, Category, Budget, AppSetting; accounting, filter, import/export, categorization | Dashboard, transactions, analytics, categories, budgets, IO, settings, API |
| Goals | Goal, GoalChange; goal validation and lock/history service | `/goals/` |
| Tasks | Task, TaskDependency, TaskChange; lifecycle/dependency service | `/tasks/` |
| Projects | Project, ProjectMilestone, ProjectChange; calculated milestone progress | `/projects/` |
| Journal | JournalEntry; explicit entry creation | `/journal/` |
| Ideas | Idea; capture, review status, user-approved conversion to task/project | `/ideas/` |
| Academics | AcademicYear, Semester, Subject, SyllabusUnit/Chapter/Topic, StudySession, AcademicExam; validated study, progress, and assessment services | `/academics/` |

The dashboard currently combines actual finance aggregates with due-today tasks, active goals/projects, today's journal entries, and active academic-year progress/upcoming assessments. Calendar/reminders, knowledge, global search, and personal AI domains remain planned.

## Schema lifecycle

Normal application startup does not create schema. The test configuration explicitly enables schema creation for isolated tests. Alembic migration `bad4acd25a54` creates finance tables for a fresh install or verifies the existing finance tables against a fixed metadata baseline; a partial or mismatched legacy schema aborts before the baseline is recorded. Migration `1acde8a4e631` adds Personal OS core tables, and `7d3b91a2c60f` adds academic structures, syllabus, sessions, and assessments.

The actual legacy database has not been provided in this session, so this runtime schema verification has only been tested on disposable databases. Back up the real database before running migrations.

## Integrity and action boundaries

- Paise remains the canonical transaction amount.
- Category deletion is blocked while transactions, AI suggestions, or budgets reference the category.
- Goal changes are snapshotted; active annual goals require explicit confirmation and a reason for protected-field changes.
- Task dependencies are checked for cycles and block task completion until prerequisites are complete.
- Idea conversion requires accepted status and an explicit user action; the source idea remains stored.
- No LLM tool layer or arbitrary SQL execution exists in the current application.
