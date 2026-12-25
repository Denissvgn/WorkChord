# task_approval Module

**Path:** `backend/app/schemas/task_approval.py`

## Description

An owner's approval of a task, recorded by an operator or the project's PM agent.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.task_domain` | `RefusalNextStep` |
| `datetime` | `date`, `datetime` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `field_validator`, `model_validator` |
| `typing` | `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_agent_tools.py"]
    n1["backend/app/routers/task_domain.py"]
    n2["backend/app/schemas/iteration.py"]
    n3["backend/app/schemas/task.py"]
    n4["backend/app/schemas/task_approval.py"]
    n5["backend/app/schemas/task_detail.py"]
    n6["backend/app/schemas/task_domain.py"]
    n7["backend/app/services/task_approval_service.py"]
    n8["backend/tests/test_task_approvals.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n6
    n0 --> n7
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n4
    n3 --> n4
    n4 --> n6
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n7 --> n3
    n7 --> n4
    n8 --> n4
    n8 --> n7
    click n0 "../modules/mcp_agent_tools.md"
    click n1 "../modules/routers_task_domain.md"
    click n2 "../modules/schemas_iteration.md"
    click n3 "../modules/schemas_task.md"
    click n4 "../modules/schemas_task_approval.md"
    click n5 "../modules/task_detail.md"
    click n6 "../modules/schemas_task_domain.md"
    click n7 "../modules/task_approval_service.md"
    click n8 "../modules/test_task_approvals.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_task_domain](../modules/routers_task_domain.md) |
| Inbound | [schemas_iteration](../modules/schemas_iteration.md) |
| Inbound | [schemas_task](../modules/schemas_task.md) |
| Inbound | [task_detail](../modules/task_detail.md) |
| Inbound | [task_approval_service](../modules/task_approval_service.md) |
| Inbound | [test_task_approvals](../modules/test_task_approvals.md) |
| Outbound | [schemas_task_domain](../modules/schemas_task_domain.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskApprovalWrite](../entities/schemas_task_approval_TaskApprovalWrite.md) | 11 | `BaseModel` | Record that the owner approved this task, on the owner's instruction. |
| [TaskApprovalRecord](../entities/schemas_task_approval_TaskApprovalRecord.md) | 43 | `BaseModel` | — |
| [TaskApprovalGateWait](../entities/TaskApprovalGateWait.md) | 65 | `BaseModel` | A prerequisite whose brief names the owner's approval as a start gate and that has none recorded. |
| [OwnerApprovalGate](../entities/schemas_task_approval_OwnerApprovalGate.md) | 72 | `BaseModel` | A prerequisite that holds a start until the owner's approval of it is recorded, as this caller may see it. |
| [OwnerApprovalWait](../entities/schemas_task_approval_OwnerApprovalWait.md) | 89 | `BaseModel` | The start of this task would be refused because an owner's approval is not recorded. The same rule decides both. |
| [TaskApprovalsResponse](../entities/TaskApprovalsResponse.md) | 101 | `BaseModel` | — |
