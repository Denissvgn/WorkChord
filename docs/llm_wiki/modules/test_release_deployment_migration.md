# test_release_deployment_migration Module

**Path:** `backend/tests/migrations/test_release_deployment_migration.py`

## Description

Release deployment history migrates reversibly on a populated store and never drops recorded events.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.models.project` | `Project` |
| `app.services.upgrade_service` | `alembic_config` |
| `datetime` | `datetime`, `timezone` |
| `pytest` | `pytest` |
| `sqlalchemy` | `MetaData`, `Table`, `create_engine`, `inspect`, `select` |
| `sqlalchemy.exc` | `IntegrityError` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/project.py"]
    n1["backend/app/services/upgrade_service.py"]
    n2["backend/tests/migrations/test_release_deployment_migration.py"]
    n2 --> n0
    n2 --> n1
    click n0 "../modules/models_project.md"
    click n1 "../modules/upgrade_service.md"
    click n2 "../modules/test_release_deployment_migration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_deployment_history_keeps_releases_and_refuses_losing_events` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
