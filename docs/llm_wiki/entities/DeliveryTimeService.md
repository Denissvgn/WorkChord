# DeliveryTimeService

**Location:** `backend/app/services/delivery_time_service.py:218`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_service](../modules/delivery_time_service.md)

## Description

_Auto-generated from `DeliveryTimeService` in `backend/app/services/delivery_time_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `record` | *(async)* `(task_id: int, data: DeliveryStagesWrite, *, now: Optional[datetime] = None) -> DeliveryStagesReceipt` | `@atomic_command` | Record what an adapter or agent knows about a task's stages, or void reported entries. |
| `_normalized` | `(entry) -> dict[str, Any]` | `@staticmethod` | — |
| `_require_reporter` | *(async)* `(task: Task, *, voids: bool) -> None` | — | Whoever may edit the project, and an agent that has or had an assignment on this task. |
| `_lock` | *(async)* `(task_id: int) -> None` | — | Serialize the writers of one task's records without changing the task. |
| `recorded` | *(async)* `(task_id: int) -> Recorded` | — | — |
| `record_github` | *(async)* `(task_id: int, facts: dict[str, Any]) -> None` | — | Record what a catch-up read, when it adds or replaces something. The caller holds the task's lock. |
| `for_task` | *(async)* `(task_id: int) -> DeliveryTimeResponse` | — | — |
| `for_iteration` | *(async)* `(iteration_id: int) -> IterationDeliveryTimeResponse` | — | — |
| `_recorded` | *(async)* `(ids: Sequence[int]) -> dict[int, Recorded]` | — | — |
| `_times` | *(async)* `(tasks: list[Task]) -> list[TaskTime]` | — | The times of each task. The number of queries does not depend on how many there are. |
| `_deployments` | *(async)* `(ids)` | — | — |
| `deployments_to_ask` | *(async)* `(task_id: int) -> list` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryTimeService (backend/app/services/delivery_time_service.py)"]
    n1["get_delivery_time (backend/app/mcp_agent_tools.py)"]
    n2["record_delivery_stages (backend/app/mcp_agent_tools.py)"]
    n3["iteration_delivery_time (backend/app/routers/task_domain.py)"]
    n4["record_delivery_stages (backend/app/routers/task_domain.py)"]
    n5["task_delivery_time (backend/app/routers/task_domain.py)"]
    n6["read_further (backend/app/services/delivery_time_github.py)"]
    n7["GitHubStatusService._record_fetched (backend/app/services/github_status_service.py)"]
    n8["World.read (backend/tests/support/delivery_time_world.py)"]
    n9["World.read_iteration (backend/tests/support/delivery_time_world.py)"]
    n10["World.report (backend/tests/support/delivery_time_world.py)"]
    n11["test_a_cleared_failure_does_not_keep_a_history_incomplete (backend/tests/test_delivery_time_catch_up.py)"]
    n12["test_a_limit_or_a_refusal_says_nothing_about_the_run_it_meets (backend/tests/test_delivery_time_catch_up.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/delivery_time_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/routers_task_domain.md"
    click n5 "../modules/routers_task_domain.md"
    click n6 "../modules/delivery_time_github.md"
    click n7 "../modules/github_status_service.md"
    click n8 "../modules/delivery_time_world.md"
    click n9 "../modules/delivery_time_world.md"
    click n10 "../modules/delivery_time_world.md"
    click n11 "../modules/test_delivery_time_catch_up.md"
    click n12 "../modules/test_delivery_time_catch_up.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_service](../modules/delivery_time_service.md) | 13 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_delivery_time` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `record_delivery_stages` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `iteration_delivery_time` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `record_delivery_stages` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `task_delivery_time` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `read_further` | call | [delivery_time_github](../modules/delivery_time_github.md) | 1 |
| `GitHubStatusService._record_fetched` | call | [github_status_service](../modules/github_status_service.md) | 1 |
| `World.read` | call | [delivery_time_world](../modules/delivery_time_world.md) | 1 |
| `World.read_iteration` | call | [delivery_time_world](../modules/delivery_time_world.md) | 1 |
| `World.report` | call | [delivery_time_world](../modules/delivery_time_world.md) | 1 |
| `test_a_cleared_failure_does_not_keep_a_history_incomplete` | call | [test_delivery_time_catch_up](../modules/test_delivery_time_catch_up.md) | 2 |
| `test_a_limit_or_a_refusal_says_nothing_about_the_run_it_meets` | call | [test_delivery_time_catch_up](../modules/test_delivery_time_catch_up.md) | 1 |

> References: showing 12 of 18 logical references; 6 omitted by the 12-row generated summary limit.
