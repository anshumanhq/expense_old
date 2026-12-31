# Data Migration Plan

## Status

**Migration code is implemented and tested on disposable SQLite databases; migration of the actual legacy database is blocked.** The source repository excludes `instance/expense_tracker.db`, and that file is not available in this checkout. No real schema inspection, backup, migration, or financial reconciliation has occurred.

The current Alembic revisions are:

- `bad4acd25a54`: creates the legacy finance schema on a fresh database. If any of the expected legacy finance tables exist, it requires all four (`categories`, `transactions`, `budgets`, `app_settings`) and compares their schema with a fixed baseline. A partial or mismatched schema aborts without recording the baseline.
- `1acde8a4e631`: adds the Personal OS goals, projects, tasks, journal, and ideas tables. Its downgrade intentionally raises an error to avoid deleting user-authored data.
- `7d3b91a2c60f`: adds academic years, semesters, subjects, unit/chapter/topic syllabus, study sessions, and assessment records. Its downgrade also refuses to delete user-authored data.

The matching-schema comparison, fresh bootstrap, and academic migration have passed tests on temporary databases. The legacy-fixture test preserved a sample transaction ID, paise amount, and description. This is not evidence that the unavailable real database matches the baseline.

## Goals and invariants

- Preserve original transaction IDs where feasible, integer paise amounts, dates, transaction types, category links, payment/account details, flags, transfer group/destination, notes, timestamps, and soft-delete timestamps.
- Preserve categories, budgets, settings, and every other existing table and record.
- Exclude transfers from income and expenditure totals, consistent with existing accounting behavior.
- Never run a migration against the only copy of the original database.
- Keep the original immutable until a migrated copy passes reconciliation and is explicitly accepted.
- Do not invent replacement rows or silently discard malformed/unmapped data.

## Preconditions

1. Obtain the original database through a secure transfer; do not add it to Git or paste secrets/data into chat.
2. Record source file size, modification time, and SHA-256 digest in a private migration log.
3. Establish a consistent snapshot by stopping writers or using SQLite's online backup API.
4. Create the backup with `sqlite3.Connection.backup()`; do not use a plain file copy as a live-database backup.
5. Open the backup read-only and verify `PRAGMA integrity_check`, table/schema inspection, and queryability. Retain both the untouched source and verified backup.
6. Record per-table counts, active/deleted transaction counts, transaction totals by type, category totals, month totals, budgets, and any existing migration revision.
7. Compare the actual schema with the checked-in finance baseline. If it differs, stop and prepare a database-specific, non-destructive migration; do not stamp or edit the baseline to force acceptance.

## Migration procedure

1. Make a disposable working copy of the verified backup. Keep the source and backup read-only.
2. Run `flask db upgrade` against that copy. A fresh database bootstraps the finance tables; a recognized legacy database must match the baseline exactly. Partial or mismatched finance tables must stop the migration.
3. Run `flask seed-default-categories` only after a successful upgrade. It initializes defaults for a fresh database and does not replace existing categories.
4. Confirm the Personal OS revision adds new tables without rewriting legacy financial rows.
5. Import September/October 2026 CSVs only if they are not already represented in the legacy database. Preview field mappings and duplicates, then import atomically. Explain every imported, skipped, or rejected row; do not double-import.
6. Save before/after reconciliation and import outcomes in a migration report, with sensitive values kept out of the repository.
7. Run integrity, migration, and application regression checks against the migrated copy. Preserve the source and backup until acceptance.

## Reconciliation gate

Do not declare migration successful until all checks pass:

- All legacy tables and row counts are accounted for, including soft-deleted rows.
- Total, active, and deleted transaction counts reconcile.
- Debit, credit, and transfer totals match exactly in paise.
- Net balance and monthly totals match exactly.
- Category/subcategory totals and transaction category references reconcile without lost historical links.
- Budget counts, amounts, months, and category relationships match.
- Transfer group/destination relationships remain intact.
- Settings and relevant timestamps are preserved.
- `PRAGMA integrity_check` reports `ok`; foreign-key checks have no unexplained violations.
- CSV results are fully explained as imported, duplicate-skipped, or rejected with row-level reasons.

Any mismatch blocks cutover. Discard the trial copy and restart from the verified backup; never overwrite the only original.

## Rollback and cutover

There is no live cutover in this work. After explicit acceptance, make another verified recovery backup and deliberately select the migrated database for application use. Keep the original identifiable and immutable for rollback. Restore must validate its source and create a recovery backup before replacing any active database.

## Unresolved inputs

- Original SQLite file and actual schema/version.
- Actual source counts and reconciliation totals.
- Whether the September/October CSV rows are already present in the database.
- Whether additional application backup files exist.
- Whether the source has additional tables, columns, constraints, or writes not represented by the checked-in legacy baseline.
