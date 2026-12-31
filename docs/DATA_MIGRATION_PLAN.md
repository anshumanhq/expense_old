# Data Migration Plan

## Status

**Not started.** The source repository excludes `instance/expense_tracker.db`; the user reported that it exists on their Windows machine, but that filesystem is not accessible in this session. No migration baseline has been created or stamped, no database has been opened, and no records have been changed.

## Goals and invariants

- Preserve original transaction IDs where feasible, all amounts exactly as integer paise, dates, transaction type, category links, payment/account details, flags, transfer group/destination, notes, creation/update timestamps, and soft-delete timestamps.
- Preserve categories, budgets, settings, and all other legacy tables.
- Exclude transfers from income and expenditure totals, consistent with the existing accounting behavior.
- Never run a migration against the only copy of the original database.
- Keep the original file untouched until the migrated copy has passed reconciliation and explicit acceptance.
- Do not invent replacement rows or silently discard malformed/unmapped data.

## Preconditions

1. Obtain the original database through a secure transfer; do not add it to Git.
2. Record the source path, file size, modification time, and SHA-256 digest in a private migration log (not in the repository if the details are sensitive).
3. Identify and stop the application process that can write to the source, or otherwise establish a consistent source snapshot.
4. Create a backup using Python's `sqlite3.Connection.backup()` API. Do not use `shutil.copy2` as a live-database backup mechanism.
5. Open the backup read-only and verify `PRAGMA integrity_check`, tables, schema, and queryability. Retain the untouched source and verified backup.
6. Record per-table row counts, active/deleted transaction counts, transaction totals by type, category totals, month totals, budgets, and migration revision.
7. Compare the database schema with the checked-in SQLAlchemy model definitions and any available migration scripts. The repository currently has no migration scripts.

## Migration implementation sequence

1. Add and test a repeatable baseline/migration strategy against a disposable copy of the verified backup. Do not call `db.create_all()` as a production migration substitute.
2. Establish a migration baseline only after confirming it exactly represents the legacy schema. Do not stamp the source or backup based on assumptions.
3. Run each Alembic migration against a fresh disposable copy; create a pre-migration backup for each trial.
4. For new Personal OS tables, use forward-only migrations that do not rewrite or delete legacy financial data. Preserve IDs and relationships; use explicit, reversible data transformations only where the target schema requires them.
5. Import September and October 2026 CSVs only if they are not already represented in the legacy database. Preview field mapping and duplicates, then import each source atomically. Avoid double-importing CSV rows already in the database.
6. Store a migration/import report with row-level outcomes, anonymized errors where appropriate, and before/after reconciliation values.
7. Validate the migrated copy, then perform application smoke/regression checks against that copy. Keep original and backup available until the user accepts the result.

## Reconciliation gate

Migration may be marked successful only after all checks pass:

- Table and row counts are accounted for, including soft-deleted rows.
- Active, deleted, and total transaction counts reconcile.
- Debit, credit, and transfer totals match exactly in paise.
- Net balance and monthly totals match exactly.
- Category/subcategory totals and category relationships reconcile; no historical category link is silently lost.
- Budget count and each budget amount/month/category relationship match.
- Transfer group and destination relationships remain intact.
- Settings and relevant timestamps are preserved.
- `PRAGMA integrity_check` reports `ok`; foreign-key checks have no unexplained violations.
- CSV import counts are explained as imported, intentionally skipped duplicates, or rejected with row-level reasons.

Any mismatch blocks cutover. Restore/recovery is done by discarding the trial copy and starting again from the verified backup; never overwrite the sole original.

## Rollback and cutover

There is no live cutover in this audit. On acceptance, first create another verified recovery backup, then explicitly select the migrated database as the application database. Keep the original database immutable and identifiable for rollback. Restore must validate the selected file and create a recovery backup before changing the active path.

## Unresolved inputs

- Original SQLite database file and actual schema/version.
- Actual source record counts and reconciliation totals.
- Whether September/October CSV rows already exist in the database.
- Whether additional application backup files exist.
- Whether the reported local database has uncommitted writes or additional tables.
