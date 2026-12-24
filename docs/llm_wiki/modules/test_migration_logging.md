# test_migration_logging Module

**Path:** `backend/tests/migrations/test_migration_logging.py`

## Description

Logging contracts for in-process Alembic upgrades.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database_runtime` | `logger` |
| `app.services.upgrade_service` | `run_alembic_upgrade` |
| `logging` | `logging` |
| `pytest` | `pytest` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database_runtime.py"]
    n1["backend/app/services/upgrade_service.py"]
    n2["backend/tests/migrations/test_migration_logging.py"]
    n2 --> n0
    n2 --> n1
    click n0 "../modules/database_runtime.md"
    click n1 "../modules/upgrade_service.md"
    click n2 "../modules/test_migration_logging.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [database_runtime](../modules/database_runtime.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_upgrade_preserves_configured_logging` | `(tmp_path, configure_database, caplog)` | `@pytest.mark.sqlite` | — |
| `test_repeated_upgrades_keep_console_logging_safe` | `(tmp_path, configure_database, monkeypatch)` | `@pytest.mark.sqlite` | — |
