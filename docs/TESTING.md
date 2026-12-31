# Testing

Run the suite with the project environment:

```text
python -m pytest -q
```

The suite covers finance arithmetic/filtering/AI failure cases, transaction CRUD and soft deletion, category-history protection, transfer destination, import validation/atomic rollback, production startup configuration, health/API response shape, SQLite backup/restore behavior, Personal OS goal/task/project/journal/idea workflows, and migration bootstrap/verification against disposable databases.

Tests use in-memory or temporary SQLite databases. They do not contain the user's original database and cannot establish actual-data reconciliation.

Most recent run during this implementation: **54 passed**. Existing `datetime.utcnow()` deprecation warnings remain in legacy models and soft-delete code.
