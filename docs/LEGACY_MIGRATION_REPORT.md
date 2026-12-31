# Legacy Migration Report

**Status: BLOCKED — real legacy database unavailable.**

## Source evidence

- The user reports a local Windows SQLite database at `instance/expense_tracker.db`.
- The database is ignored by Git and was not present in the repository checkout.
- No real schema inspection, backup, row count, data import, or financial reconciliation has been performed.
- The two CSV import files remain as local ignored files; they were removed from public Git history at the user's request.

## Verification performed on disposable databases

- A fresh SQLite database upgraded through all checked-in Alembic revisions successfully.
- A schema-matching disposable legacy database retained a sample transaction's ID, paise amount, and description through migration.
- A partial legacy schema was rejected without creating Personal OS tables.
- These checks validate migration behavior, not the contents or compatibility of the user's real database.

## Reconciliation

No actual before/after metrics are available. Transaction counts, active/deleted counts, debit/credit/transfer totals, category/month totals, budgets, and transfer relationships remain unverified. Do not mark migration complete or use the real database with the new migration until the database is securely available, backed up, inspected, and reconciled per `DATA_MIGRATION_PLAN.md`.
