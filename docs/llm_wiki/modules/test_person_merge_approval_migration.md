# test_person_merge_approval_migration Module

**Path:** `backend/tests/migrations/test_person_merge_approval_migration.py`

## Description

Merge approvals gain people and operators: agents' rows keep their meaning and a downgrade keeps every row.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.models.agent` | `AgentActor`, `AgentTaskAssignment` |
| `app.models.identity` | `Principal` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.services.upgrade_service` | `alembic_config` |
| `app.utils.time` | `utc_now` |
| `importlib` | `importlib` |
| `pytest` | `pytest` |
| `sqlalchemy` | `JSON`, `column`, `create_engine`, `delete`, `inspect`, `select`, `table` |
| `sqlalchemy.exc` | `IntegrityError` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/models/identity.py"]
    n2["backend/app/models/project.py"]
    n3["backend/app/models/task.py"]
    n4["backend/app/models/task_merge_approval.py"]
    n5["backend/app/services/upgrade_service.py"]
    n6["backend/app/utils/time.py"]
    n7["backend/tests/migrations/test_person_merge_approval_migration.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n6
    n1 --> n6
    n2 --> n0
    n2 --> n3
    n2 --> n6
    n3 --> n0
    n3 --> n2
    n3 --> n6
    n4 --> n6
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/models_agent.md"
    click n1 "../modules/models_identity.md"
    click n2 "../modules/models_project.md"
    click n3 "../modules/models_task.md"
    click n4 "../modules/task_merge_approval.md"
    click n5 "../modules/upgrade_service.md"
    click n6 "../modules/time.md"
    click n7 "../modules/test_person_merge_approval_migration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [task_merge_approval](../modules/task_merge_approval.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_agent_approvals_upgrade_and_a_downgrade_refuses_to_drop_people_approvals` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
