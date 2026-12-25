# OwnerApprovalWait

**Location:** `backend/app/schemas/task_approval.py:89`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_approval](../modules/schemas_task_approval.md)

## Description

The start of this task would be refused because an owner's approval is not recorded. The same rule decides both.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `code` | `Literal['owner_approval_required']` | `code` | No | No | `'owner_approval_required'` | — | — | The code the start refusal and the start blockers use. |
| `total` | `int` | `total` | Yes | No | — | ge=1 | — | All prerequisites that wait for an approval. |
| `gates` | `list[OwnerApprovalGate]` | `gates` | Yes | No | — | max_length=10 | — | The first 10 of them by task ID. |
| `next_step` | `RefusalNextStep` | `next_step` | Yes | No | — | — | — | What this caller can do: record_owner_approval, ask_approval_recorder, or move_approval_gate when the prerequisite is a summary. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnerApprovalWait (backend/app/schemas/task_approval.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/iteration.py"]
    n3["backend/app/schemas/task.py"]
    n4["waits_for (backend/app/services/task_approval_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_task_approval.md"
    click n2 "../modules/schemas_iteration.md"
    click n3 "../modules/schemas_task.md"
    click n4 "../modules/task_approval_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_approval](../modules/schemas_task_approval.md) | 0 | `code`, `gates`, `next_step`, `total` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration` | import | [schemas_iteration](../modules/schemas_iteration.md) | — |
| `task` | import | [schemas_task](../modules/schemas_task.md) | — |
| `waits_for` | call | [task_approval_service](../modules/task_approval_service.md) | 1 |
