# RetainedWork

**Location:** `backend/app/schemas/task.py:230`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task](../modules/schemas_task.md)

## Description

A released attempt with output awaiting a new, authorized delivery.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `run_id` | `int` | `run_id` | Yes | No | — | — | — | — |
| `kind` | `Literal['unclassified', 'draft', 'local_commit']` | `kind` | No | No | `'unclassified'` | — | — | — |
| `evidence_revision` | `str \| None` | `evidence_revision` | No | Yes | `None` | — | — | — |
| `remaining_hours` | `float \| None` | `remaining_hours` | No | Yes | `None` | — | — | — |
| `estimate_state` | `Literal['current', 'review_required', 'never_reviewed']` | `estimate_state` | No | No | `'never_reviewed'` | — | — | — |
| `reviewed_at` | `datetime \| None` | `reviewed_at` | No | Yes | `None` | — | — | — |
| `reviewed_by` | `int \| None` | `reviewed_by` | No | Yes | `None` | — | — | — |
| `previous_hours` | `float \| None` | `previous_hours` | No | Yes | `None` | — | — | — |
| `review_reason` | `Literal['basis_changed', 'missing_evidence'] \| None` | `review_reason` | No | Yes | `None` | — | — | — |
| `_context` | `str \| None` | `_context` | No | Yes | `PrivateAttr(default=None)` | — | — | — |
| `_task_id` | `int \| None` | `_task_id` | No | Yes | `PrivateAttr(default=None)` | — | — | — |
| `_project_id` | `int \| None` | `_project_id` | No | Yes | `PrivateAttr(default=None)` | — | — | — |
| `_release_id` | `int \| None` | `_release_id` | No | Yes | `PrivateAttr(default=None)` | — | — | — |
| `_executor` | `int \| None` | `_executor` | No | Yes | `PrivateAttr(default=None)` | — | — | — |
| `_binding` | `int \| None` | `_binding` | No | Yes | `PrivateAttr(default=None)` | — | — | — |
| `_member` | `int \| None` | `_member` | No | Yes | `PrivateAttr(default=None)` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RetainedWork (backend/app/schemas/task.py)"]
    n1["BaseModel"]
    n2["_project (backend/app/services/retained_work.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_task.md"
    click n2 "../modules/retained_work.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task](../modules/schemas_task.md) | 0 | `_binding`, `_context`, `_executor`, `_member`, `_project_id`, `_release_id`, `_task_id`, `estimate_state`, `evidence_revision`, `kind`, `previous_hours`, `remaining_hours` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_project` | call | [retained_work](../modules/retained_work.md) | 1 |
