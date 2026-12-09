# test_task_approvals_migration Module

**Path:** `backend/tests/migrations/test_task_approvals_migration.py`

## Description

Owner approvals get their own table: each names its recorder, and a downgrade never drops a recorded one.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.models.identity` | `Principal` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.task_approval` | `TaskApproval` |
| `app.services.upgrade_service` | `alembic_config` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date` |
| `importlib` | `importlib` |
| `pytest` | `pytest` |
| `sqlalchemy` | `create_engine`, `delete`, `inspect`, `select` |
| `sqlalchemy.exc` | `IntegrityError` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/identity.py"]
    n1["backend/app/models/project.py"]
    n2["backend/app/models/task.py"]
    n3["backend/app/models/task_approval.py"]
    n4["backend/app/services/upgrade_service.py"]
    n5["backend/app/utils/time.py"]
    n6["backend/tests/migrations/test_task_approvals_migration.py"]
    n0 --> n5
    n1 --> n2
    n1 --> n5
    n2 --> n1
    n2 --> n5
    n3 --> n5
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    click n0 "../modules/models_identity.md"
    click n1 "../modules/models_project.md"
    click n2 "../modules/models_task.md"
    click n3 "../modules/models_task_approval.md"
    click n4 "../modules/upgrade_service.md"
    click n5 "../modules/time.md"
    click n6 "../modules/test_task_approvals_migration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [models_task_approval](../modules/models_task_approval.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_the_table_checks_each_recorder_and_a_downgrade_refuses_to_drop_approvals` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
