# TaskApprovalService

**Location:** `backend/app/services/task_approval_service.py:124`
**Kind:** Class
**Bases:** —
**Module:** [task_approval_service](../modules/task_approval_service.md)

## Description

_Auto-generated from `TaskApprovalService` in `backend/app/services/task_approval_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `tasks` | `()` | `@property` | — |
| `read` | *(async)* `(task_id) -> dict` | — | — |
| `record` | *(async)* `(task_id, data, *, commit = True) -> dict` | — | Record the owner's approval of one task; the audit carries the record's reason. |
| `_record` | *(async)* `(task_id, data, reason, *, commit = True)` | `@atomic_command` | — |
| `_recorder` | *(async)* `(authority)` | — | How the recorder is named on the record: its kind and display name. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApprovalService (backend/app/services/task_approval_service.py)"]
    n1["get_task_approvals (backend/app/mcp_agent_tools.py)"]
    n2["record_owner_approval (backend/app/mcp_agent_tools.py)"]
    n3["record_task_approval (backend/app/routers/task_domain.py)"]
    n4["task_approvals (backend/app/routers/task_domain.py)"]
    n5["TaskDetailService.detail (backend/app/services/task_detail_service.py)"]
    n6["test_an_agent_dependant_waits_for_the_approval_then_begins (backend/tests/test_task_approvals.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/task_approval_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/routers_task_domain.md"
    click n5 "../modules/task_detail_service.md"
    click n6 "../modules/test_task_approvals.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_approval_service](../modules/task_approval_service.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_task_approvals` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `record_owner_approval` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `record_task_approval` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `task_approvals` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `TaskDetailService.detail` | call | [task_detail_service](../modules/task_detail_service.md) | 1 |
| `test_an_agent_dependant_waits_for_the_approval_then_begins` | call | [test_task_approvals](../modules/test_task_approvals.md) | 1 |
