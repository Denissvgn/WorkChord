# Database portability policy

WorkChord supports two explicit SQLAlchemy runtime URLs during the PostgreSQL
migration window:

- `sqlite+aiosqlite://...` for development, tests, and the supported legacy
  source database;
- `postgresql+psycopg://...` for PostgreSQL through Psycopg 3 in both async
  application and synchronous migration/inspection paths.

No other SQLite or PostgreSQL driver is part of the support contract. Database
credentials and connection-policy values must not be logged; use the redacted
database summary exposed by `app.database` for diagnostics.

The production fallback allowed value is always false. PostgreSQL production
support is declared only by the signed post-cutover publication for the actual
release boundary. At that boundary SQLite production support is removed;
SQLite remains available only for direct development, tests, and the frozen
read-only migration source. Repository support code or a synthetic evidence
chain is not proof that a particular deployment completed cutover.

`DATABASE_PROCESS_ROLE=web` permits at most 20 pooled connections per process
(15 steady plus 5 overflow by default). `delivery_worker` permits at most 10
(8 plus 2 in the approved deployment contract). One-shot migration and
inspection paths always use `NullPool` and do not consume a persistent pool
allocation.

## Initial schema and future migrations

New databases are created by the single frozen initial revision
`20260928_0001`. It includes the complete application schema, constraints,
indexes, UTC timestamp types, and task recovery fences. Schema creation does
not seed application data. Future schema changes use new Alembic revisions.

Databases created by earlier unreleased builds are outside this revision chain.
Keep a backup if their development data is needed, then point `DATABASE_URL`
at a new empty database and run schema initialization followed by explicit
repairs. Never stamp the initial revision onto an old or unversioned schema.
The upgrade command refuses those databases without modifying them. It does
not delete or automatically reset an existing database.

The initial revision has no destructive downgrade. Recovery uses a complete
backup and its matching application image; disposable development databases
may be recreated explicitly.

## Operational command boundary

Application startup only asserts that the configured schema is Alembic-current.
It does not run DDL.

- `python -m app.cli.upgrade --check` performs read-only inspection from any
  process role.
- The `migration` role runs `python -m app.cli.upgrade --schema-only` to
  bootstrap an empty target, or `python -m app.cli.upgrade --no-repairs` to
  upgrade a recognized database. It never creates application-owned rows.
  A database already at the head revision returns before the project-identity
  history scan, so a routine start does not reread the retained history. A
  database with a pending migration is scanned before any change. The scan
  reads every retained history row in bounded pages, so it has no row limit
  and its memory does not grow with the history; its duration does. It
  refuses with `data_changed: false` when a retained row predates the project
  it names (`project_identity_ambiguous`), cannot be read as JSON
  (`project_history_invalid`), or holds a single value larger than 16 MiB
  (`project_history_scan_limit`). See
  [upgrading a database with a long retained history](runbooks/postgresql-operations.md#upgrading-a-database-with-a-long-retained-history).
- After schema work succeeds, the separate `repair` role runs
  `python -m app.cli.upgrade --repairs-only` to serialize post-copy seed and
  compatibility repairs on an already current schema.
- The migration command rejects a combined migration-and-repair invocation;
  set `DATABASE_POOL_SIZE=1` and `DATABASE_MAX_OVERFLOW=0` for both one-shot
  roles, as shown in the Compose topology.

PostgreSQL schema upgrades and repairs take a session advisory lock. A
non-empty PostgreSQL upgrade also requires
`--external-backup-reference <operator-reference>`; `--skip-backup` only skips
the automatic SQLite file backup and cannot bypass the PostgreSQL backup/PITR
gate.

### Built-in saved views

The repair step adds any missing built-in saved view. On an existing one it
changes only the description, and only while that is still exactly the text an
earlier release supplied. Names, filters, sorting, ownership and any other
description stay as stored.

The description changes are committed together and need no schema migration. If
an upgrade stops before the repair step finishes, run
`python -m app.cli.upgrade --repairs-only` again as the `repair` role; it is
safe to repeat.

A schema downgrade does not change saved views. The repair step of WorkChord
1.14.2 and earlier, however, rewrites every field of the built-in views with
that release's defaults. Before you go back to such a release, copy anything
that was changed in a built-in view directly in the database, and reapply it
after that release's repair step.
