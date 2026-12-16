# test_pipeline_row_cap Module

**Path:** `backend/tests/test_pipeline_row_cap.py`

## Description

The agent pipeline row cap counts only the tasks the pipeline can show.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor` |
| `app.models.task` | `Task` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.services.agent_service` | `AgentService`, `hash_api_key` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_team_pm_recovery` | `recovery_api` |
| `urllib.parse` | `urlencode` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/models/task.py"]
    n2["backend/app/query_limits.py"]
    n3["backend/app/services/agent_service.py"]
    n4["backend/tests/test_delivery_scenarios.py"]
    n5["backend/tests/test_pipeline_row_cap.py"]
    n6["backend/tests/test_team_pm_recovery.py"]
    n0 --> n1
    n1 --> n0
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n1
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n6 --> n0
    n6 --> n1
    n6 --> n3
    click n0 "../modules/models_agent.md"
    click n1 "../modules/models_task.md"
    click n2 "../modules/query_limits.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/test_delivery_scenarios.md"
    click n5 "../modules/test_pipeline_row_cap.md"
    click n6 "../modules/test_team_pm_recovery.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [query_limits](../modules/query_limits.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_team_pm_recovery](../modules/test_team_pm_recovery.md) |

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
| `test_pipeline_pages_are_complete_and_scope_bound_above_legacy_cap` | *(async)* `(delivery_store, monkeypatch)` | — | — |
