# database Module

**Path:** `backend/tests/support/database.py`

## Description

Safety-fenced lifecycle management for disposable test databases.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `Settings` |
| `app.database_config` | `parse_database_configuration` |
| `contextlib` | `contextmanager` |
| `dataclasses` | `dataclass` |
| `os` | `os` |
| `pathlib` | `Path` |
| `psycopg` | `psycopg`, `sql`, `psycopg`, `sql` |
| `re` | `re` |
| `sqlalchemy.engine` | `URL`, `make_url` |
| `tempfile` | `tempfile` |
| `typing` | `Any`, `Iterator` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/database_config.py"]
    n2["backend/tests/conftest.py"]
    n3["backend/tests/support/__init__.py"]
    n4["backend/tests/support/database.py"]
    n5["backend/tests/support/lock_races.py"]
    n6["backend/tests/support/runtime_peer.py"]
    n7["backend/tests/test_database_harness.py"]
    n8["scripts/ci/serve_disposable_api.py"]
    n9["scripts/ci/serve_disposable_oidc.py"]
    n10["scripts/load/service_worksets.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n3
    n2 --> n4
    n3 --> n4
    n4 --> n0
    n4 --> n1
    n5 --> n4
    n6 --> n4
    n7 --> n3
    n7 --> n4
    n8 --> n0
    n8 --> n4
    n9 --> n4
    n10 --> n4
    click n0 "../modules/config.md"
    click n1 "../modules/database_config.md"
    click n2 "../modules/conftest.md"
    click n3 "../modules/support___init__.md"
    click n4 "../modules/support_database.md"
    click n5 "../modules/lock_races.md"
    click n6 "../modules/runtime_peer.md"
    click n7 "../modules/test_database_harness.md"
    click n8 "../modules/serve_disposable_api.md"
    click n9 "../modules/serve_disposable_oidc.md"
    click n10 "../modules/service_worksets.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [conftest](../modules/conftest.md) |
| Inbound | [support___init__](../modules/support___init__.md) |
| Inbound | [lock_races](../modules/lock_races.md) |
| Inbound | [runtime_peer](../modules/runtime_peer.md) |
| Inbound | [test_database_harness](../modules/test_database_harness.md) |
| Inbound | [serve_disposable_api](../modules/serve_disposable_api.md) |
| Inbound | [serve_disposable_oidc](../modules/serve_disposable_oidc.md) |
| Inbound | [service_worksets](../modules/service_worksets.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [database_config](../modules/database_config.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [UnsafeDatabaseTarget](../entities/UnsafeDatabaseTarget.md) | 40 | `RuntimeError` | Raised before a fixture could touch a non-test database target. |
| [PostgresTestDatabase](../entities/PostgresTestDatabase.md) | 111 | — | One uniquely named PostgreSQL database owned by a fixture. |
| [PostgresTestDatabaseManager](../entities/PostgresTestDatabaseManager.md) | 132 | — | Create and drop isolated PostgreSQL databases through a local admin URL. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `server_sqlite_connect_args` | `(database_url: str) -> dict[str, Any]` | — | The driver options that the server gives a SQLite database, its lock wait among them. |
| `_deployment_environment` | `(explicit: str \| None) -> str` | — | — |
| `assert_safe_test_database_url` | `(database_url: str \| URL, *, deployment_environment: str \| None = None, allowed_postgres_hosts: frozenset[str] = DEFAULT_POSTGRES_HOSTS, allowed_sqlite_root: Path \| None = None) -> URL` | — | Return a parsed URL only when it is unambiguously test-owned. |
| `_render` | `(url: URL) -> str` | — | — |
| `_psycopg_render` | `(url: URL) -> str` | — | Render a SQLAlchemy Psycopg URL as a libpq/Psycopg connection URL. |
