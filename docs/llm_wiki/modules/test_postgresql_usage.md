# test_postgresql_usage Module

**Path:** `backend/tests/database/test_postgresql_usage.py`

## Description

The local check runner counts a PostgreSQL test by the connections it opens.

## Imports

| Source | Symbols |
|--------|---------|
| `pathlib` | `Path` |
| `psycopg` | `psycopg` |
| `pytest` | `pytest` |
| `scripts.ci.session_plugins` | `postgresql_usage` |
| `sqlalchemy` | `create_engine`, `text` |
| `sqlalchemy.engine` | `make_url` |
| `sqlalchemy.ext.asyncio` | `create_async_engine` |
| `sqlalchemy.pool` | `NullPool` |
| `sys` | `sys` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_every_way_of_connecting_that_tests_use_is_recorded` | *(async)* `(postgres_database, monkeypatch)` | `@pytest.mark.postgresql`, `@pytest.mark.allow_network` | — |
