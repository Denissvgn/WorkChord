# TaskOwnerApprovalWait

**Location:** `backend/app/schemas/iteration.py:186`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

A planned task whose start would be refused until the owner's approval of a prerequisite is recorded.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `task_title` | `str` | `task_title` | Yes | No | — | — | — | — |
| `wait` | `OwnerApprovalWait` | `wait` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskOwnerApprovalWait (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["IterationService._owner_approval_waits (backend/app/services/iteration_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/iteration_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `task_id`, `task_title`, `wait` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `IterationService._owner_approval_waits` | call | [iteration_service](../modules/iteration_service.md) | 1 |
