# test_pipeline_row_cap Module

**Path:** `backend/tests/test_pipeline_row_cap.py`

## Description

The agent pipeline row cap counts only the tasks the pipeline can show.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.task` | `Task` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.agent` | `AgentPipelinePageQuery` |
| `app.services.agent_service` | `AgentService` |
| `app.services.pipeline_read_service` | `InvalidPipelineCursor`, `PipelineReadService` |
| `app.services.task_service` | `TaskService` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/task.py"]
    n1["backend/app/query_limits.py"]
    n2["backend/app/schemas/agent.py"]
    n3["backend/app/services/agent_service.py"]
    n4["backend/app/services/pipeline_read_service.py"]
    n5["backend/app/services/task_service.py"]
    n6["backend/tests/test_delivery_scenarios.py"]
    n7["backend/tests/test_pipeline_row_cap.py"]
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n5 --> n0
    n5 --> n1
    n6 --> n0
    n6 --> n3
    n6 --> n5
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/models_task.md"
    click n1 "../modules/query_limits.md"
    click n2 "../modules/schemas_agent.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/pipeline_read_service.md"
    click n5 "../modules/task_service.md"
    click n6 "../modules/test_delivery_scenarios.md"
    click n7 "../modules/test_pipeline_row_cap.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [query_limits](../modules/query_limits.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [pipeline_read_service](../modules/pipeline_read_service.md) |
| Outbound | [task_service](../modules/task_service.md) |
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
| `test_pipeline_pages_are_complete_and_scope_bound_above_legacy_cap` | *(async)* `(delivery_store)` | — | — |
