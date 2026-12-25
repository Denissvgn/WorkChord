# OwnerApprovalGate

**Location:** `backend/app/schemas/task_approval.py:72`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_approval](../modules/schemas_task_approval.md)

## Description

A prerequisite that holds a start until the owner's approval of it is recorded, as this caller may see it.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `title` | `Optional[str]` | `title` | No | Yes | `None` | — | — | Null when the caller cannot read the prerequisite. |
| `status` | `Optional[str]` | `status` | No | Yes | `None` | — | — | The prerequisite's status: with resolved or closed only the approval is missing on it. Null when the caller cannot read it. |
| `accepted` | `Optional[bool]` | `accepted` | No | Yes | `None` | — | — | The prerequisite's work is accepted. Acceptance is not the owner's approval. Null when the caller cannot read it. |
| `can_record` | `bool` | `can_record` | Yes | No | — | — | — | This caller may record the owner's approval, on the owner's instruction. |
| `record_blocker` | `Optional[str]` | `record_blocker` | No | Yes | `None` | — | — | Why this caller cannot record it: approval_recorder_required, or approval_requires_leaf_work for a summary. |
| `record_commands` | `dict[str, str]` | `record_commands` | No | No | factory: `dict` | — | — | The REST route and MCP tool that record the approval; empty when can_record is false. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnerApprovalGate (backend/app/schemas/task_approval.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_task_approval.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_approval](../modules/schemas_task_approval.md) | 0 | `accepted`, `can_record`, `record_blocker`, `record_commands`, `status`, `task_id`, `title` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
