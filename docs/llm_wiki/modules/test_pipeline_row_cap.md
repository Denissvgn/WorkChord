# test_pipeline_row_cap Module

**Path:** `backend/tests/test_pipeline_row_cap.py`

## Description

The agent pipeline row cap counts only the tasks the pipeline can show.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.task` | `Task` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.services.agent_service` | `AgentService` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/task.py"]
    n1["backend/app/query_limits.py"]
    n2["backend/app/services/agent_service.py"]
    n3["backend/tests/test_delivery_scenarios.py"]
    n4["backend/tests/test_pipeline_row_cap.py"]
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/models_task.md"
    click n1 "../modules/query_limits.md"
    click n2 "../modules/agent_service.md"
    click n3 "../modules/test_delivery_scenarios.md"
    click n4 "../modules/test_pipeline_row_cap.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [query_limits](../modules/query_limits.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `pipeline_ids` | `(pipeline)` | — | — |
| `add_tasks` | *(async)* `(db, template, count, **values)` | — | — |
| `test_subtasks_of_deferred_parents_do_not_count_toward_the_pipeline_cap` | *(async)* `(delivery_store)` | — | — |
| `test_more_shown_tasks_than_the_cap_still_refuses` | *(async)* `(delivery_store)` | — | — |
