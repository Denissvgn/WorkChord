# TaskApprovalGateWait

**Location:** `backend/app/schemas/task_approval.py:63`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_approval](../modules/schemas_task_approval.md)

## Description

A prerequisite whose brief names the owner's approval as a start gate and that has none recorded.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `title` | `Optional[str]` | `title` | No | Yes | `None` | — | — | Left out when the caller cannot read the prerequisite. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApprovalGateWait (backend/app/schemas/task_approval.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_task_approval.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_approval](../modules/schemas_task_approval.md) | 0 | `task_id`, `title` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
