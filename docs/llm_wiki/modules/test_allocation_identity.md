# test_allocation_identity Module

**Path:** `backend/tests/migrations/test_allocation_identity.py`

## Description

Forward allocation identity migration preserves history and sequence high water.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.models.calendar` | `Calendar` |
| `app.models.identity` | `Principal`, `CommandAudit` |
| `app.models.recovery` | `ApplicationSnapshot` |
| `app.models.team_member` | `TeamMember` |
| `app.services.upgrade_service` | `alembic_config` |
| `datetime` | `date` |
| `pytest` | `pytest` |
| `sqlalchemy` | `create_engine`, `MetaData`, `Table`, `select`, `text` |
| `sqlalchemy.engine` | `make_url` |
| `tests.support.legacy_iteration` | `insert_legacy_iteration` |
| `uuid` | `UUID` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/calendar.py"]
    n1["backend/app/models/identity.py"]
    n2["backend/app/models/recovery.py"]
    n3["backend/app/models/team_member.py"]
    n4["backend/app/services/upgrade_service.py"]
    n5["backend/tests/migrations/test_allocation_identity.py"]
    n6["backend/tests/support/legacy_iteration.py"]
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    click n0 "../modules/models_calendar.md"
    click n1 "../modules/models_identity.md"
    click n2 "../modules/recovery.md"
    click n3 "../modules/team_member.md"
    click n4 "../modules/upgrade_service.md"
    click n5 "../modules/test_allocation_identity.md"
    click n6 "../modules/legacy_iteration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_calendar](../modules/models_calendar.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [recovery](../modules/recovery.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |
| Outbound | [legacy_iteration](../modules/legacy_iteration.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_lifetimes_backfill_and_retained_ids_are_never_reallocated` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
