# test_model_archive_migration Module

**Path:** `backend/tests/migrations/test_model_archive_migration.py`

## Description

_Auto-generated from `backend/tests/migrations/test_model_archive_migration.py`._

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `alembic.script` | `ScriptDirectory` |
| `app.models.agent` | `AgentModelBinding` |
| `app.services.upgrade_service` | `alembic_config` |
| `app.utils.time` | `utc_now` |
| `pytest` | `pytest` |
| `sqlalchemy` | `create_engine`, `inspect`, `text` |
| `sqlalchemy.orm` | `Session` |
| `tests.test_model_catalog_cleanup` | `model` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/services/upgrade_service.py"]
    n2["backend/app/utils/time.py"]
    n3["backend/tests/migrations/test_model_archive_migration.py"]
    n4["backend/tests/test_model_catalog_cleanup.py"]
    n0 --> n2
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    click n0 "../modules/models_agent.md"
    click n1 "../modules/upgrade_service.md"
    click n2 "../modules/time.md"
    click n3 "../modules/test_model_archive_migration.md"
    click n4 "../modules/test_model_catalog_cleanup.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_model_catalog_cleanup](../modules/test_model_catalog_cleanup.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_archive_downgrade_preserves_catalog_state` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
| `test_archived_binding_prevents_lossy_downgrade` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
