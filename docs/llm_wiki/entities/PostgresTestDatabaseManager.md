# PostgresTestDatabaseManager

**Location:** `backend/tests/support/database.py:119`
**Kind:** Class
**Bases:** —
**Module:** [support_database](../modules/support_database.md)

## Description

Create and drop isolated PostgreSQL databases through a local admin URL.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(admin_url: str, *, deployment_environment: str \| None = None, allowed_hosts: frozenset[str] = DEFAULT_POSTGRES_HOSTS) -> None` | — | — |
| `_target_url` | `(name: str) -> URL` | — | — |
| `create` | `(*, template: str \| None = None) -> PostgresTestDatabase` | — | Create one contract-shaped database and return its facts. |
| `_drop_name` | `(name: str) -> None` | — | — |
| `drop` | `(database: PostgresTestDatabase) -> None` | — | Drop one database previously returned by this manager. |
| `cleanup` | `() -> None` | — | Best-effort deterministic cleanup for every database still owned. |
| `database` | `() -> Iterator[PostgresTestDatabase]` | `@contextmanager` | Create and always drop one database around a test block. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PostgresTestDatabaseManager (backend/tests/support/database.py)"]
    n1["postgres_database (backend/tests/conftest.py)"]
    n2["postgres_schema_template (backend/tests/conftest.py)"]
    n3["backend/tests/support/__init__.py"]
    n4["test_template_copies_are_isolated_and_drop_the_shared_role_with_the_last_database (backend/tests/test_postgresql_lifecycle.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/support_database.md"
    click n1 "../modules/conftest.md"
    click n2 "../modules/conftest.md"
    click n3 "../modules/support___init__.md"
    click n4 "../modules/test_postgresql_lifecycle.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [support_database](../modules/support_database.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `postgres_database` | call | [conftest](../modules/conftest.md) | 1 |
| `postgres_schema_template` | call | [conftest](../modules/conftest.md) | 1 |
| `__init__` | import | [support___init__](../modules/support___init__.md) | — |
| `test_template_copies_are_isolated_and_drop_the_shared_role_with_the_last_database` | call | [test_postgresql_lifecycle](../modules/test_postgresql_lifecycle.md) | 2 |
