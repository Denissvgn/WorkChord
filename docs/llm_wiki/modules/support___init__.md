# __init__ Module

**Path:** `backend/tests/support/__init__.py`

## Description

Reusable test infrastructure for database and concurrency qualification.

## Imports

| Source | Symbols |
|--------|---------|
| `.` | `working_day` |
| `.database` | `PostgresTestDatabase`, `PostgresTestDatabaseManager`, `UnsafeDatabaseTarget`, `assert_safe_test_database_url` |
| `.factories` | `LegacySQLiteFactory`, `MappedModelFactory` |
| `.faults` | `AsyncBarrier`, `FailureInjector`, `FrozenClock` |
| `.schema` | `cross_dialect_schema_diff`, `schema_snapshot` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/support/__init__.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/support___init__.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (9) |
| Outbound | `backend` (5) |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
