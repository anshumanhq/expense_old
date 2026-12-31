# Backup and Restore

## Manual backup

With the project environment active, run:

```text
python scripts/backup.py
```

The script uses SQLite's online backup API, writes a timestamped file under `backups/`, and verifies it with `PRAGMA integrity_check`. A missing source database is reported without creating an empty backup.

## Restore

Stop the application before restoring. Run:

```text
python scripts/restore.py backups/<backup-file>.db --confirm
```

The script validates that the source is a readable SQLite database with a transactions table and required transaction columns, verifies referential integrity, and creates a recovery backup of the active database before atomically replacing it. Without `--confirm`, restore is refused. Do not restore a database while the application is using it.

The backup and restore functions have automated tests using disposable databases. The user's actual database is not available in this environment, so no real data backup or restore has been performed.

## Current limitations

- Scheduled backups, retention, a UI preview/confirmation flow, and backup history are not implemented yet.
- Recovery files can contain sensitive financial data; keep `backups/` private and excluded from Git.
