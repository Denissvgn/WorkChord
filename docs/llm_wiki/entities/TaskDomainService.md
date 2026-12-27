# TaskDomainService

**Location:** `backend/app/services/task_domain_service.py:216`
**Kind:** Class
**Bases:** —
**Module:** [task_domain_service](../modules/task_domain_service.md)

## Description

_Auto-generated from `TaskDomainService` in `backend/app/services/task_domain_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `tasks` | `()` | `@property` | — |
| `ownership` | *(async)* `(task_id, *, lock = False)` | — | — |
| `_policy_task` | *(async)* `(task_id)` | — | — |
| `allowed_actions` | *(async)* `(task_id, *, root_blocker = False)` | — | — |
| `command` | *(async)* `(task_id: int, data: TaskActionRequest)` | `@atomic_command` | — |
| `_offer_owner_acceptance` | *(async)* `(task, authority, actions)` | — | Say whether this owner may accept the task as owner, and point their refused review there when they may. |
| `_hold_for_merge_availability` | *(async)* `(task, authority)` | — | Closed work whose delivery pull request is not verified as merged can return to Implemented. |
| `_hold_for_merge` | *(async)* `(task, data)` | — | Return prematurely closed work to Implemented without rewriting its history. |
| `_cancel_execution` | *(async)* `(task, data)` | — | — |
| `_commitment` | *(async)* `(task, data)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskDomainService (backend/app/services/task_domain_service.py)"]
    n1["apply_task_command (backend/app/mcp_agent_tools.py)"]
    n2["get_task_actions (backend/app/mcp_agent_tools.py)"]
    n3["task_actions (backend/app/routers/task_domain.py)"]
    n4["task_command (backend/app/routers/task_domain.py)"]
    n5["TaskDetailService.my_work (backend/app/services/task_detail_service.py)"]
    n6["release_execution (backend/app/services/task_domain_service.py)"]
    n7["resolved_work (backend/tests/test_acceptance_attribution.py)"]
    n8["test_manual_handoff_and_reopened_work (backend/tests/test_acceptance_attribution.py)"]
    n9["test_dependency_requires_current_acceptance_and_blocks_manual_start (backend/tests/test_delivery_dependencies.py)"]
    n10["follow_reopen (backend/tests/test_delivery_merge_prerequisites.py)"]
    n11["accepted_work (backend/tests/test_delivery_metrics.py)"]
    n12["test_observations_survive_hierarchy_moves_reopen_and_deletion (backend/tests/test_delivery_metrics.py)"]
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
    click n0 "../modules/task_domain_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/routers_task_domain.md"
    click n5 "../modules/task_detail_service.md"
    click n6 "../modules/task_domain_service.md"
    click n7 "../modules/test_acceptance_attribution.md"
    click n8 "../modules/test_acceptance_attribution.md"
    click n9 "../modules/test_delivery_dependencies.md"
    click n10 "../modules/test_delivery_merge_prerequisites.md"
    click n11 "../modules/test_delivery_metrics.md"
    click n12 "../modules/test_delivery_metrics.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_domain_service](../modules/task_domain_service.md) | 11 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `apply_task_command` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_task_actions` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `task_actions` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `task_command` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `TaskDetailService.my_work` | call | [task_detail_service](../modules/task_detail_service.md) | 1 |
| `release_execution` | call | [task_domain_service](../modules/task_domain_service.md) | 1 |
| `resolved_work` | call | [test_acceptance_attribution](../modules/test_acceptance_attribution.md) | 2 |
| `test_manual_handoff_and_reopened_work` | call | [test_acceptance_attribution](../modules/test_acceptance_attribution.md) | 1 |
| `test_dependency_requires_current_acceptance_and_blocks_manual_start` | call | [test_delivery_dependencies](../modules/test_delivery_dependencies.md) | 2 |
| `follow_reopen` | call | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) | 1 |
| `accepted_work` | call | [test_delivery_metrics](../modules/test_delivery_metrics.md) | 2 |
| `test_observations_survive_hierarchy_moves_reopen_and_deletion` | call | [test_delivery_metrics](../modules/test_delivery_metrics.md) | 1 |

> References: showing 12 of 44 logical references; 32 omitted by the 12-row generated summary limit.
