# test_profile_capacity_migrations Module

**Path:** `backend/tests/test_profile_capacity_migrations.py`

## Description

Preserve legacy absence identities and report conflicting person calendars.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.models.calendar` | `Calendar` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile`, `Vacation` |
| `app.services.upgrade_service` | `alembic_config` |
| `datetime` | `UTC`, `date`, `datetime` |
| `pytest` | `pytest` |
| `sqlalchemy` | `MetaData`, `Table`, `create_engine`, `select` |
| `sqlalchemy.engine` | `make_url` |
| `tests.support.legacy_iteration` | `insert_legacy_iteration` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/calendar.py"]
    n1["backend/app/models/team_member.py"]
    n2["backend/app/services/upgrade_service.py"]
    n3["backend/tests/support/legacy_iteration.py"]
    n4["backend/tests/test_profile_capacity_migrations.py"]
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/models_calendar.md"
    click n1 "../modules/team_member.md"
    click n2 "../modules/upgrade_service.md"
    click n3 "../modules/legacy_iteration.md"
    click n4 "../modules/test_profile_capacity_migrations.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_calendar](../modules/models_calendar.md) |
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
| `test_legacy_backfill_retains_ids_deduplicates_and_reports_conflict` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
