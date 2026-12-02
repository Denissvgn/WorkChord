# legacy_iteration Module

**Path:** `backend/tests/support/legacy_iteration.py`

## Description

Insert iterations using the schema shared by the historical revisions.

## Imports

| Source | Symbols |
|--------|---------|
| `sqlalchemy` | `Column`, `Date`, `Integer`, `MetaData`, `String`, `Table` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/migrations/test_allocation_identity.py"]
    n1["backend/tests/migrations/test_annual_calendar_migration.py"]
    n2["backend/tests/migrations/test_capacity_adjustment_migration.py"]
    n3["backend/tests/migrations/test_profile_identity.py"]
    n4["backend/tests/migrations/test_project_identity.py"]
    n5["backend/tests/support/legacy_iteration.py"]
    n6["backend/tests/test_profile_capacity_migrations.py"]
    n0 --> n5
    n1 --> n5
    n2 --> n5
    n3 --> n5
    n4 --> n5
    n6 --> n5
    click n0 "../modules/test_allocation_identity.md"
    click n1 "../modules/test_annual_calendar_migration.md"
    click n2 "../modules/test_capacity_adjustment_migration.md"
    click n3 "../modules/test_profile_identity.md"
    click n4 "../modules/test_project_identity.md"
    click n5 "../modules/legacy_iteration.md"
    click n6 "../modules/test_profile_capacity_migrations.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_allocation_identity](../modules/test_allocation_identity.md) |
| Inbound | [test_annual_calendar_migration](../modules/test_annual_calendar_migration.md) |
| Inbound | [test_capacity_adjustment_migration](../modules/test_capacity_adjustment_migration.md) |
| Inbound | [test_profile_identity](../modules/test_profile_identity.md) |
| Inbound | [test_project_identity](../modules/test_project_identity.md) |
| Inbound | [test_profile_capacity_migrations](../modules/test_profile_capacity_migrations.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `insert_legacy_iteration` | `(db, **values)` | — | — |
