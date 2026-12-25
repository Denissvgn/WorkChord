# TaskApprovalsResponse

**Location:** `backend/app/schemas/task_approval.py:101`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_approval](../modules/schemas_task_approval.md)

## Description

_Auto-generated from `TaskApprovalsResponse` in `backend/app/schemas/task_approval.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `approval_gate` | `bool` | `approval_gate` | Yes | No | — | — | — | The task's brief names the owner's approval as a start gate: work that depends on it starts only once an approval is recorded. Without the gate an approval is advisory. |
| `approvals` | `list[TaskApprovalRecord]` | `approvals` | No | No | factory: `list` | — | — | Newest first. |
| `waiting_on` | `list[TaskApprovalGateWait]` | `waiting_on` | No | No | factory: `list` | — | — | Prerequisites of this task that gate its start on an owner's approval not recorded yet. |
| `advisory` | `Literal[True]` | `advisory` | No | No | `True` | — | — | An approval never resolves, closes or accepts work and never counts as an independent review. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApprovalsResponse (backend/app/schemas/task_approval.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["task_approvals (backend/app/routers/task_domain.py)"]
    n4["backend/app/schemas/task_detail.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_task_approval.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/task_detail.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_approval](../modules/schemas_task_approval.md) | 0 | `advisory`, `approval_gate`, `approvals`, `task_id`, `waiting_on` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `task_approvals` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `task_detail` | import | [task_detail](../modules/task_detail.md) | — |
