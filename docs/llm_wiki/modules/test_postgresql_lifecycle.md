# test_postgresql_lifecycle Module

**Path:** `backend/tests/test_postgresql_lifecycle.py`

## Description

Real-server smoke for create, migrate, exercise, and drop lifecycle.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `alembic` | `command` |
| `alembic.config` | `Config` |
| `app.database` | `Base` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `sqlalchemy` | `create_engine`, `text` |
| `sqlalchemy.pool` | `NullPool` |
| `tests.support` | `PostgresTestDatabaseManager`, `UnsafeDatabaseTarget` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/tests/support/__init__.py"]
    n2["backend/tests/test_postgresql_lifecycle.py"]
    n2 --> n0
    n2 --> n1
    click n0 "../modules/app_database.md"
    click n1 "../modules/support___init__.md"
    click n2 "../modules/test_postgresql_lifecycle.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [support___init__](../modules/support___init__.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_postgresql_database_lifecycle_from_empty_database` | `(postgres_database) -> None` | `@pytest.mark.postgresql`, `@pytest.mark.integration`, `@pytest.mark.destructive`, `@pytest.mark.allow_network` | — |
| `test_a_schema_database_is_an_empty_contract_shaped_copy_of_the_mapped_schema` | `(postgres_schema_database) -> None` | `@pytest.mark.postgresql`, `@pytest.mark.integration`, `@pytest.mark.destructive`, `@pytest.mark.allow_network` | — |
| `test_template_copies_are_isolated_and_drop_the_shared_role_with_the_last_database` | `() -> None` | `@pytest.mark.postgresql`, `@pytest.mark.integration`, `@pytest.mark.destructive`, `@pytest.mark.allow_network` | — |
