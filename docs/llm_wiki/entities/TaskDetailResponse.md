# TaskDetailResponse

**Location:** `backend/app/schemas/task_detail.py:40`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [task_detail](../modules/task_detail.md)

## Description

_Auto-generated from `TaskDetailResponse` in `backend/app/schemas/task_detail.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task` | `TaskResponse` | `task` | Yes | No | — | — | — | — |
| `ancestors` | `list[TaskReference]` | `ancestors` | Yes | No | — | — | — | — |
| `ancestors_complete` | `bool` | `ancestors_complete` | Yes | No | — | — | — | — |
| `children` | `TaskReferencePage` | `children` | Yes | No | — | — | — | — |
| `dependencies` | `TaskReferencePage` | `dependencies` | Yes | No | — | — | — | — |
| `execution_context_complete` | `bool` | `execution_context_complete` | No | No | `False` | — | — | — |
| `reviewer_name` | `str \| None` | `reviewer_name` | No | Yes | `None` | — | — | — |
| `postponement` | `TaskPostponementRecord \| None` | `postponement` | No | Yes | `None` | — | — | The open postponement of postponed work, with each reactivation requirement and whether it is met. |
| `approvals` | `TaskApprovalsResponse \| None` | `approvals` | No | Yes | `None` | — | — | The owner's approvals recorded on this task by an operator or the project's PM agent, whether its brief makes one a start gate for its dependants, and which of its own prerequisites it waits on for an approval. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskDetailResponse (backend/app/schemas/task_detail.py)"]
    n1["BaseModel"]
    n2["task_detail (backend/app/routers/task_domain.py)"]
    n3["TaskDetailService.detail (backend/app/services/task_detail_service.py)"]
    n4["build_examples (scripts/generate_mobile_contract_fixtures.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/task_detail.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/task_detail_service.md"
    click n4 "../modules/generate_mobile_contract_fixtures.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_detail](../modules/task_detail.md) | 0 | `ancestors`, `ancestors_complete`, `approvals`, `children`, `dependencies`, `execution_context_complete`, `postponement`, `reviewer_name`, `task` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `task_detail` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `TaskDetailService.detail` | call | [task_detail_service](../modules/task_detail_service.md) | 1 |
| `build_examples` | call | [generate_mobile_contract_fixtures](../modules/generate_mobile_contract_fixtures.md) | 1 |
