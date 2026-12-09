# test_profile_merge_tombstone_migration Module

**Path:** `backend/tests/migrations/test_profile_merge_tombstone_migration.py`

## Description

Profiles gain an empty tombstone reference; the downgrade keeps every profile and refuses to lose a merge.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.services.upgrade_service` | `alembic_config` |
| `importlib` | `importlib` |
| `pytest` | `pytest` |
| `sqlalchemy` | `sa`, `create_engine`, `inspect`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/upgrade_service.py"]
    n1["backend/tests/migrations/test_profile_merge_tombstone_migration.py"]
    n1 --> n0
    click n0 "../modules/upgrade_service.md"
    click n1 "../modules/test_profile_merge_tombstone_migration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [upgrade_service](../modules/upgrade_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_tombstone_columns_start_empty_and_downgrade_only_without_merges` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
