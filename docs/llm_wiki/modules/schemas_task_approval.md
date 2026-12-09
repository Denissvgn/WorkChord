# task_approval Module

**Path:** `backend/app/schemas/task_approval.py`

## Description

An owner's approval of a task, recorded by an operator or the project's PM agent.

## Imports

| Source | Symbols |
|--------|---------|
| `datetime` | `date`, `datetime` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `field_validator`, `model_validator` |
| `typing` | `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_agent_tools.py"]
    n1["backend/app/routers/task_domain.py"]
    n2["backend/app/schemas/task_approval.py"]
    n3["backend/app/schemas/task_detail.py"]
    n4["backend/tests/test_task_approvals.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    n1 --> n3
    n3 --> n2
    n4 --> n2
    click n0 "../modules/mcp_agent_tools.md"
    click n1 "../modules/routers_task_domain.md"
    click n2 "../modules/schemas_task_approval.md"
    click n3 "../modules/task_detail.md"
    click n4 "../modules/test_task_approvals.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_task_domain](../modules/routers_task_domain.md) |
| Inbound | [task_detail](../modules/task_detail.md) |
| Inbound | [test_task_approvals](../modules/test_task_approvals.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskApprovalWrite](../entities/schemas_task_approval_TaskApprovalWrite.md) | 9 | `BaseModel` | Record that the owner approved this task, on the owner's instruction. |
| [TaskApprovalRecord](../entities/schemas_task_approval_TaskApprovalRecord.md) | 41 | `BaseModel` | — |
| [TaskApprovalGateWait](../entities/TaskApprovalGateWait.md) | 63 | `BaseModel` | A prerequisite whose brief names the owner's approval as a start gate and that has none recorded. |
| [TaskApprovalsResponse](../entities/TaskApprovalsResponse.md) | 70 | `BaseModel` | — |
