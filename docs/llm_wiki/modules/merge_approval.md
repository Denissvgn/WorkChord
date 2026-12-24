# merge_approval Module

**Path:** `backend/app/schemas/merge_approval.py`

## Description

The receipt of an approval that waits for its delivery merge, for agents and people alike.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.task_domain` | `RefusalNextStep` |
| `datetime` | `datetime` |
| `pydantic` | `BaseModel`, `Field` |
| `typing` | `Any`, `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/schemas/agent.py"]
    n1["backend/app/schemas/merge_approval.py"]
    n2["backend/app/schemas/task.py"]
    n3["backend/app/schemas/task_domain.py"]
    n4["backend/app/services/merge_approval_service.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
    n2 --> n1
    n4 --> n1
    click n0 "../modules/schemas_agent.md"
    click n1 "../modules/merge_approval.md"
    click n2 "../modules/schemas_task.md"
    click n3 "../modules/schemas_task_domain.md"
    click n4 "../modules/merge_approval_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [schemas_agent](../modules/schemas_agent.md) |
| Inbound | [schemas_task](../modules/schemas_task.md) |
| Inbound | [merge_approval_service](../modules/merge_approval_service.md) |
| Outbound | [schemas_task_domain](../modules/schemas_task_domain.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AgentMergeApprovalReceipt](../entities/AgentMergeApprovalReceipt.md) | 11 | `BaseModel` | A non-closing independent approval of one exact submitted candidate, waiting for its merge. |
