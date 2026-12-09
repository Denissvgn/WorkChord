# test_task_update_scheduler_dates Module

**Path:** `backend/tests/test_task_update_scheduler_dates.py`

## Description

A task update that names a scheduler-owned date is refused, never silently dropped.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `PlanningConflict` |
| `app.main` | `app` |
| `app.models.task` | `Task` |
| `app.refusal_next_steps` | `next_step_for` |
| `app.schemas.agent` | `AgentTaskPatch` |
| `app.schemas.task` | `TaskBatchUpdateItem`, `TaskUpdate` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/main.py"]
    n2["backend/app/models/task.py"]
    n3["backend/app/refusal_next_steps.py"]
    n4["backend/app/schemas/agent.py"]
    n5["backend/app/schemas/task.py"]
    n6["backend/tests/test_delivery_scenarios.py"]
    n7["backend/tests/test_task_update_scheduler_dates.py"]
    n0 --> n2
    n0 --> n3
    n1 --> n0
    n4 --> n5
    n5 --> n0
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/commands.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/models_task.md"
    click n3 "../modules/refusal_next_steps.md"
    click n4 "../modules/schemas_agent.md"
    click n5 "../modules/schemas_task.md"
    click n6 "../modules/test_delivery_scenarios.md"
    click n7 "../modules/test_task_update_scheduler_dates.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [commands](../modules/commands.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [refusal_next_steps](../modules/refusal_next_steps.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [schemas_task](../modules/schemas_task.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_every_update_schema_refuses_a_scheduler_date_with_the_schedule_route` | `(build, field)` | `@pytest.mark.parametrize('field', ['start_date', 'end_date'])`, `@pytest.mark.parametrize('build', [lambda field: TaskUpdate.model_validate({field: '2027-01-05'}), lambda field: AgentTaskPatch.model_validate({'expected_version': 1, field: '2027-01-05'}), lambda field: TaskBatchUpdateItem.model_validate({'task_id': 1, 'update': {field: '2027-01-05'}})], ids=['task_update', 'agent_task_patch', 'batch_item'])` | — |
| `test_updates_without_dates_still_validate` | `()` | — | — |
| `test_put_task_refuses_dates_and_leaves_the_task_unchanged` | *(async)* `(delivery_store)` | — | — |
